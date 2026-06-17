from products.models import Coupon
from django.contrib import admin
from .models import Category,Product,ProductImage,ColorVariant,SizeVariant,Coupon

admin.site.register(Category)

class ProductImageAdmin(admin.StackedInline):
    model = ProductImage

class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageAdmin]
    list_display = ['product_name','price']

@admin.register(ColorVariant)
class ColorVariantAdmin(admin.ModelAdmin):
    model = ColorVariant
    list_display = ['color_name','price']

   

@admin.register(SizeVariant)
class SizeVariantAdmin(admin.ModelAdmin):
    model = SizeVariant
    list_display = ['size_name','price']



admin.site.register(Product,ProductAdmin)
admin.site.register(ProductImage)
admin.site.register(Coupon)