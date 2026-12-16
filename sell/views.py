from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import render
import os


# Create your views here.
def sell(request):
    pdf_dir = os.path.join(settings.MEDIA_ROOT, 'pdf')
    os.makedirs(pdf_dir, exist_ok=True)
    my_list = []
    for file in os.listdir(pdf_dir):
        if file.endswith(".pdf"):
            file = file[:len(file)-4]
            my_list.append(file)
    return render(request, 'sell/sell.html', {'go': my_list})


def open_pdf(request, slug):
    pdf_path = os.path.join(settings.MEDIA_ROOT, 'pdf', slug + '.pdf')
    if not os.path.isfile(pdf_path):
        raise Http404
    with open(pdf_path, 'rb') as pdf:
        response = HttpResponse(pdf.read(), content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename='+slug+'.pdf'
        return response
