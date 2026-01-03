from django.shortcuts import render

def home_selector(request):
    return render(request, 'pdfmenu.html')
