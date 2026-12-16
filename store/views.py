from django.shortcuts import render
from basic.models import Stock, Item, Farmer
from django.contrib.auth.decorators import login_required


# Create your views here.
@login_required(login_url='/login')
def store(request):
    my_list = {}
    my_list2 = Stock.objects.filter(master=request.user)
    for i in Item.objects.all():
        stocks = Stock.objects.filter(item=i, master=request.user)
        my_list[i.name] = sum(stock.quantity for stock in stocks)
    farmer = Farmer.objects.filter(user=request.user)
    return render(request, 'store/store.html', {'dict': my_list, 'dict2': my_list2, 'Farmer': farmer})
