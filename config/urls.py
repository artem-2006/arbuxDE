from django.contrib import admin
from django.urls import path
from shop.views import (
    index, login_view, logout_view, product_detail, 
    add_to_cart, cart_view, checkout, orders_list, order_detail, delete_position
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='home'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('product/<int:pk>/', product_detail, name='product_details'),
    path('add-to-cart/<int:pk>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart_view, name='cart_view'),
    path('checkout/', checkout, name='checkout'),
    path('orders/', orders_list, name='orders_list'),
    path('orders/<int:pk>/', order_detail, name='order_detail'),
    path('orders/delete/<int:pos_id>/', delete_position, name='delete_position'),
]