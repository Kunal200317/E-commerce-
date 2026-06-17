from django.shortcuts import render,redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect,HttpResponse
from django.contrib.auth import authenticate,login,logout
from .models import Profile, Cart, CartItems
from products.models import Product, SizeVariant,Coupon
from base.email import send_invoice_email

import razorpay
from django.conf import settings



def user_login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        user_obj = User.objects.filter(username = email )
        if not user_obj.exists():
            messages.warning(request, "User not found")
            return HttpResponseRedirect(request.path_info)
        
        if not user_obj[0].profile.is_email_verified:
            messages.warning(request, "Please verify your email")
            return HttpResponseRedirect(request.path_info)
        
        user_obj = authenticate(request, username = email, password = password)
        if user_obj is None:
            messages.warning(request, "Invalid credentials")
            return HttpResponseRedirect(request.path_info)

        if user_obj:
            login(request, user_obj)
            messages.success(request, "User logged in successfully")
            return redirect("/")
    return render(request, 'accounts/login.html')


def user_register(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        user_obj = User.objects.filter(username = email)
        if user_obj.exists():
            messages.warning(request, "User already exists")
            return HttpResponseRedirect(request.path_info)

        user_obj = User.objects.create(first_name = first_name,last_name = last_name,username = email,email = email)    
        user_obj.set_password(password)
        user_obj.save()

        messages.success(request, "An email has been sent on your mail.")
        return HttpResponseRedirect(request.path_info)
        
        
    return render(request, 'accounts/register.html')


def activate_email(request,email_token):
    try:
        profile = Profile.objects.get(email_token = email_token)
        if not profile.is_email_verified:
            profile.is_email_verified = True
            profile.save()
            messages.success(request, "Email verified successfully")
            return redirect("/")
        else:
            messages.warning(request, "Email already verified")
            return HttpResponseRedirect(request.path_info)
    except Exception as e:
        return HttpResponse("Invalid Email token")

def cart(request): # 9
    if not request.user.is_authenticated:
        messages.warning(request, "Please login to view your cart.")
        return redirect('login')
    cart_obj=None    
    try:
        cart_obj, created = Cart.objects.get_or_create(user=request.user, is_paid=False)
    except Exception as e:
        print(e) 

    context = {
        'cart': cart_obj,
    }
    if request.method == "POST":
        coupon = request.POST.get("coupon")
        coupon_obj = Coupon.objects.filter(coupon_code = coupon , is_expried = False)
        if not coupon_obj.exists():
            messages.warning(request,"Invalid Coupon")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        
        if cart_obj.get_cart_total() < coupon_obj.first().minimum_amount:
            messages.warning(request,f"Minimum amount of {coupon_obj.first().minimum_amount} not reached")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))   

        if coupon_obj.first().is_expried:
            messages.warning(request,"Coupon is expired")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        
        if cart_obj.coupon:
            messages.warning(request,"Coupon already applied")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    
        cart_obj.coupon = coupon_obj.first()
        cart_obj.save()
        messages.success(request,"Coupon applied successfully")
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

    if cart_obj and cart_obj.get_cart_total() > 0:
        client = razorpay.Client(auth=(settings.RAZORPAY_API_KEY, settings.RAZORPAY_API_SECRET))
        payment = client.order.create({
            'amount': int(cart_obj.get_cart_total() * 100),
            "currency":"INR",
            "payment_capture":'1' 
        })

        cart_obj.razorpay_order_id = payment['id']
        cart_obj.save()

        context['payment'] = payment

    return render(request, 'accounts/cart.html', context)

def remove_coupon(request,cart_uid):
    cart = Cart.objects.get(uid=cart_uid)
    cart.coupon = None
    cart.save()
    messages.success(request,"Coupon removed successfully")
    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def add_to_cart(request, uid):
    if not request.user.is_authenticated:
        messages.warning(request, "Please login to add items to your cart.")
        return redirect('login')
        
    try:
        product = Product.objects.get(uid=uid)
        size_variant = request.GET.get('size')
        quantity = int(request.GET.get('quantity', 1))
        
        cart_obj, _ = Cart.objects.get_or_create(user=request.user, is_paid=False)
        
        size_obj = None
        if size_variant and size_variant != 'None' and size_variant != '':
            try:
                size_obj = SizeVariant.objects.get(size_name=size_variant)
            except SizeVariant.DoesNotExist:
                pass
                
        cart_item, item_created = CartItems.objects.get_or_create(
            cart=cart_obj,
            product=product,
            size_variant=size_obj
        )
        
        if not item_created:
            cart_item.quantity += quantity
        else:
            cart_item.quantity = quantity
        cart_item.save()
        
        messages.success(request, f"{product.product_name} added to cart.")
    except Exception as e:
        print(f"Error adding to cart: {e}")
        messages.error(request, "Something went wrong while adding to cart.")
        
    return redirect('cart')


def remove_cart(request, uid):
    if not request.user.is_authenticated:
        return redirect('login')
        
    try:
        cart_item = CartItems.objects.get(uid=uid, cart__user=request.user)
        product_name = cart_item.product.product_name
        cart_item.delete()
        messages.success(request, f"{product_name} removed from cart.")
    except Exception as e:
        print(f"Error removing from cart: {e}")
        messages.error(request, "Could not remove item from cart.")
        
    return redirect('cart')


def update_cart_item(request, uid):
    if not request.user.is_authenticated:
        return redirect('login')
        
    try:
        cart_item = CartItems.objects.get(uid=uid, cart__user=request.user)
        quantity = int(request.GET.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, "Cart updated successfully.")
        else:
            cart_item.delete()
            messages.success(request, "Item removed from cart.")
    except Exception as e:
        print(f"Error updating cart: {e}")
        messages.error(request, "Could not update cart quantity.")
        
    return redirect('cart')


def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('/')


def payment_success(request):
    try:
        order_id = request.GET.get("order_id")
        cart = Cart.objects.get(razorpay_order_id = order_id)
        cart.is_paid = True
        cart.save()
        
        # Send invoice PDF to the user's email
        send_invoice_email(cart.user.email, cart)
    except Exception as e:
        print(f"Error in payment success: {e}")
        
    return HttpResponse("payment_success.html")    