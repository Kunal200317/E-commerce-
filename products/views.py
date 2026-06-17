from django.shortcuts import render
from django.http import HttpResponse
from .models import Product,SizeVariant


def get_products(request,slug):
    try:
        product = Product.objects.get(slug = slug)
        context = {'product':product}
        if request.GET.get('size'):
            size = request.GET.get('size')
            price = get_product_price_by_size(product,size)
            context['Selected_size'] = size
            context['Updated_price'] = price
            
        return render(request,'products/product.html', context)
    except Exception as e:
        print(e)    
        return HttpResponse("Product not found")


def get_product_price_by_size(product,size):
    return product.price + SizeVariant.objects.get(size_name = size).price
