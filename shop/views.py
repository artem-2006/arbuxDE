from django.shortcuts import render, redirect, get_object_or_404
from .models import Products, Users, Orders, OrderPosition, StockItems, Variants, Category
from django.contrib import messages


def index(request):
    products = Products.objects.all()
    categories = Category.objects.all()
    return render(request, 'index.html', {'products': products, 'categories': categories})


def product_detail(request, pk):
    product = get_object_or_404(Products, pk=pk)
    return render(request, 'product_detail.html', {'product': product})


def login_view(request):
    if request.method == 'POST':
        login = request.POST.get('login')
        user = Users.objects.filter(login=login).first()
        if user:
            request.session['user_id'] = user.id
            request.session['user_fio'] = f"{user.last_name} {user.first_name} {user.ser_name}"
            request.session['user_role'] = user.role.role
            return redirect('home')
        return render(request, 'login.html', {'error': 'Пользователь не найден'})
    return render(request, 'login.html')


def logout_view(request):
    request.session.flush()
    return redirect('home')


def add_to_cart(request, pk):
    if request.method == 'POST':
        variant_id = request.POST.get('variant_id')
        count = int(request.POST.get('count', 1))
        
        if 'cart' not in request.session:
            request.session['cart'] = {}
        
        cart = request.session['cart']
        cart_key = f"{pk}_{variant_id}" 
        
        if cart_key in cart:
            cart[cart_key]['count'] += count
        else:
            cart[cart_key] = {
                'product_id': pk,
                'variant_id': variant_id,
                'count': count
            }
        
        request.session.modified = True 
        messages.success(request, "Товар добавлен в корзину!")
    return redirect('cart_view')


def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_sum = 0
    
    for key, item in cart.items():
        product = Products.objects.get(id=item['product_id'])
        variant = Variants.objects.get(id=item['variant_id'])
        price = product.final_price
        item_total = price * item['count']
        total_sum += item_total
        
        cart_items.append({
            'product': product,
            'variant': variant,
            'count': item['count'],
            'price': price,
            'item_total': item_total
        })
        
    return render(request, 'cart.html', {'cart_items': cart_items, 'total_sum': total_sum})


def checkout(request):
    cart = request.session.get('cart', {})
    user_id = request.session.get('user_id')
    
    if not cart or not user_id:
        return redirect('home')

    study_date = "01.06.2027" 
    
    user = Users.objects.get(id=user_id)
    order = Orders.objects.create(order_date=study_date, user=user)

    for key, item in cart.items():
        product = Products.objects.get(id=item['product_id'])
        variant = Variants.objects.get(id=item['variant_id'])
        
        OrderPosition.objects.create(
            order=order,        
            product=product,
            variant=variant,
            count=item['count'],
            price_of_one=product.final_price
        )
        
        stock = StockItems.objects.get(product=product, variant=variant)
        stock.available_count -= item['count']
        stock.save()
    
    del request.session['cart']
    messages.success(request, "Заказ успешно оформлен!")
    return redirect('home')


def orders_list(request):
    if request.session.get('user_role') not in ['Администратор', 'Менеджер']:
        return redirect('home')
        
    orders = Orders.objects.all().order_by('-id')
    return render(request, 'orders_list.html', {'orders': orders})


def order_detail(request, pk):
    if request.session.get('user_role') not in ['Администратор', 'Менеджер']:
        return redirect('home')
        
    order = get_object_or_404(Orders, pk=pk)

    if request.method == 'POST':
        variant_id = request.POST.get('variant_id')
        product_id = request.POST.get('product_id')
        count = int(request.POST.get('count', 1))
        
        product = Products.objects.get(id=product_id)
        variant = Variants.objects.get(id=variant_id)
        
        OrderPosition.objects.create(
            order=order,
            product=product,
            variant=variant,
            count=count,
            price_of_one=product.final_price
        )
        return redirect('order_detail', pk=pk)

    items = order.orderposition_set.all()
    total = sum(item.count * item.price_of_one for item in items)
    all_products = Products.objects.all()
    
    return render(request, 'order_detail.html', {
        'order': order, 
        'items': items, 
        'total': total,
        'all_products': all_products
    })


def delete_position(request, pos_id):
    if request.session.get('user_role') not in ['Администратор', 'Менеджер']:
        return redirect('home')
        
    pos = get_object_or_404(OrderPosition, pk=pos_id)
    order_id = pos.order.id
    pos.delete()
    return redirect('order_detail', pk=order_id)