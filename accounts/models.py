import razorpay
from products.models import Coupon
from django.db import models
from base.models import BaseModel
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid
from base.email import send_account_activation_email
from products.models import Product, ColorVariant, SizeVariant  # 1

class Profile(BaseModel):
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name="profile")
    is_email_verified = models.BooleanField(default=False)
    email_token = models.CharField(max_length=100,null=True,blank=True)
    profile_image = models.ImageField(upload_to="profile", null=True, blank=True)

    def get_cart_count(self): # 2
        cart = Cart.objects.filter(user=self.user, is_paid=False).first()
        if cart:
            return cart.cart_items.count()
        return 0
    def __str__(self):    
        return self.user.username    

@receiver(post_save, sender=User)
def send_email_token(sender, instance, created, **kwargs):
    try:
        if created:
            email_token = str(uuid.uuid4())
            # Create the profile and save the token
            Profile.objects.create(user=instance, email_token=email_token)
            email = instance.email
            send_account_activation_email(email, email_token)
    except Exception as e:
        print(f"Error in sending email signal: {e}")

class Cart(BaseModel): # 3
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="carts")
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL,null = True, blank = True)
    is_paid = models.BooleanField(default=False)
    razorpay_order_id = models.CharField(max_length = 100,null = True,blank = True)
    razorpay_payment_id = models.CharField(max_length = 100,null = True,blank = True)
    razorpay_payment_signature = models.CharField(max_length = 100,null = True,blank = True)

    def get_cart_subtotal(self): # 4
        total = 0
        for cart_item in self.cart_items.all():
            total += cart_item.get_total_price()

        if self.coupon:
            if self.coupon.minimum_amount <= total:
                 total -=self.coupon.discount_price
        return total

    def get_cart_total(self): # 5
        return self.get_cart_subtotal()



    def __str__(self):    
        return self.user.username    

class CartItems(BaseModel): # 6
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    color_variant = models.ForeignKey(ColorVariant, on_delete=models.SET_NULL, null=True, blank=True)
    size_variant = models.ForeignKey(SizeVariant, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.IntegerField(default=1)

    def get_product_price(self): # 7
        price = self.product.price
        if self.size_variant:
            price += self.size_variant.price
        if self.color_variant:
            price += self.color_variant.price
        return price

    def get_total_price(self): # 8
        return self.get_product_price() * self.quantity

    def __str__(self):    
        return self.product.product_name
