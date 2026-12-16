from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from basic.models import Item, Stock
import datetime
import os

from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from .forms import InventoryActionForm, ItemEntryForm

# Create your views here.
@login_required(login_url='/login/')
def buy(request):
    item_form = ItemEntryForm()
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_item':
            item_form = ItemEntryForm(request.POST)
            if item_form.is_valid():
                name = item_form.cleaned_data['name']
                price = float(item_form.cleaned_data['price'])
                item = Item.objects.filter(name=name).first()
                if item is None:
                    item = Item.objects.create(
                        name=name,
                        max_storage_time=365,
                        price=price,
                    )
                else:
                    item.price = price
                    item.save(update_fields=['price'])
                Stock.objects.create(
                    master=request.user,
                    item=item,
                    quantity=item_form.cleaned_data['quantity'],
                    stored_date=timezone.localdate(),
                )
                messages.success(request, 'Item added to your inventory.')
                return redirect('buy')
        elif action in ('buy', 'sell'):
            action_form = InventoryActionForm(request.POST)
            if action_form.is_valid():
                item = get_object_or_404(Item, pk=action_form.cleaned_data['item_id'])
                quantity = action_form.cleaned_data['quantity']
                if action == 'buy':
                    Stock.objects.create(
                        master=request.user,
                        item=item,
                        quantity=quantity,
                        stored_date=timezone.localdate(),
                    )
                    messages.success(request, 'Inventory updated. No payment was made.')
                    return redirect('buy')

                with transaction.atomic():
                    stocks = list(
                        Stock.objects.select_for_update()
                        .filter(master=request.user, item=item)
                        .order_by('stored_date', 'pk')
                    )
                    available = sum(stock.quantity for stock in stocks)
                    if available >= quantity:
                        remaining = quantity
                        for stock in stocks:
                            if remaining == 0:
                                break
                            deducted = min(stock.quantity, remaining)
                            remaining -= deducted
                            if deducted == stock.quantity:
                                stock.delete()
                            else:
                                stock.quantity -= deducted
                                stock.save(update_fields=['quantity'])

                if available < quantity:
                    messages.error(request, 'Not enough of this item in your inventory to sell.')
                else:
                    messages.success(request, 'Inventory updated. No payment was made.')
                return redirect('buy')
            messages.error(request, 'Choose a valid item and enter a quantity greater than zero.')
        else:
            messages.error(request, 'Choose an item action.')

    items = []
    for item in Item.objects.order_by('name'):
        total_quantity = (
            Stock.objects.filter(item=item).aggregate(total=Sum('quantity'))['total'] or 0
        )
        my_quantity = (
            Stock.objects.filter(item=item, master=request.user)
            .aggregate(total=Sum('quantity'))['total'] or 0
        )
        items.append({
            'item': item,
            'total_quantity': total_quantity,
            'my_quantity': my_quantity,
        })
    return render(request, 'buy/buy.html', {'item_form': item_form, 'items': items})


def write_pdf(request):

    now = datetime.datetime.now()
    name = 'Statistics' + now.strftime("%d-%m-%Y") + '.pdf'
    pdf_dir = os.path.join(settings.MEDIA_ROOT, 'pdf')
    os.makedirs(pdf_dir, exist_ok=True)
    pdf_path = os.path.join(pdf_dir, name)
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30,
                            bottomMargin=18)
    doc.pagesize = landscape(A4)
    elements = []

    data = [
        ["<b>S.No.</b>", "<b>Item</b>", "<b>Price</b>", "<b>Quantity</b>"],
    ]

    items = Item.objects.all()
    n = 0
    for i in items:
        total = 0
        n += 1
        for s in Stock.objects.filter(item=i):
            total += s.quantity
        data.append([str(n), str(i.name), str(i.price), str(total)])

    # TODO: Get this line right instead of just copying it from the docs
    style = TableStyle([('ALIGN', (1, 1), (-2, -2), 'RIGHT'),
                        ('TEXTCOLOR', (1, 1), (-2, -2), colors.red),
                        ('VALIGN', (0, 0), (0, -1), 'TOP'),
                        ('TEXTCOLOR', (0, 0), (0, -1), colors.blue),
                        ('ALIGN', (0, -1), (-1, -1), 'CENTER'),
                        ('VALIGN', (0, -1), (-1, -1), 'MIDDLE'),
                        ('TEXTCOLOR', (0, -1), (-1, -1), colors.green),
                        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.black),
                        ('BOX', (0, 0), (-1, -1), 0.25, colors.black),
                        ])

    # Configure style and word wrap
    s = getSampleStyleSheet()
    s.add(ParagraphStyle(name='Center', alignment=TA_CENTER))
    s = s["BodyText"]
    s.wordWrap = 'CJK'
    data2 = [[Paragraph(cell, s) for cell in row] for row in data]
    t = Table(data2)
    t.setStyle(style)

    ptext = '<font size=40>ANNADAATA FOOD CO.OP </font>'
    elements.append(Paragraph(ptext, s))
    elements.append(Spacer(1, 20))

    ptext = '<font size=20>Statistics on %s</font>' % (now.strftime("%d-%m-%Y"))
    elements.append(Paragraph(ptext, s))
    elements.append(Spacer(1, 20))

    elements.append(t)

    # Send the data and build the file
    doc.build(elements)
    return redirect('/buy')
