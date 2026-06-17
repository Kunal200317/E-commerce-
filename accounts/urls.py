from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('activate/<email_token>/', views.activate_email, name='activate_email'),
    path('cart/', views.cart, name='cart'),
    path('add-to-cart/<uid>/', views.add_to_cart, name='add_to_cart'),
    path('remove-cart/<uid>/', views.remove_cart, name='remove_cart'),
    path('update-cart-item/<uid>/', views.update_cart_item, name='update_cart_item'),
    path('logout/', views.user_logout, name='logout'),
    path('remove-coupon/<cart_uid>/',views.remove_coupon,name="remove_coupon"),
    path('payment-success/',views.payment_success,name='payment_success')
]
