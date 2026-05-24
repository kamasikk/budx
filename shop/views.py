from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from .models import Category, Product, Cart, Order, OrderItem
import json


def get_cart(request):
    if not request.session.session_key:
        request.session.create()
    return Cart.objects.filter(session_key=request.session.session_key)


def cart_count(request):
    return get_cart(request).count()


def index(request):
    categories = Category.objects.all()
    featured = Product.objects.filter(featured=True, available=True)[:8]
    all_products = Product.objects.filter(available=True)
    cart_items = get_cart(request)
    total = sum(item.get_total() for item in cart_items)
    context = {
        'categories': categories,
        'featured': featured,
        'all_products': all_products,
        'cart_count': cart_items.count(),
        'cart_total': total,
    }
    return render(request, 'shop/index.html', context)


def category(request, slug):
    cat = get_object_or_404(Category, slug=slug)
    products = cat.products.filter(available=True)
    categories = Category.objects.all()
    cart_items = get_cart(request)
    total = sum(item.get_total() for item in cart_items)
    context = {
        'category': cat,
        'products': products,
        'categories': categories,
        'cart_count': cart_items.count(),
        'cart_total': total,
    }
    return render(request, 'shop/category.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related = Product.objects.filter(category=product.category, available=True).exclude(id=product.id)[:4]
    cart_items = get_cart(request)
    total = sum(item.get_total() for item in cart_items)
    context = {
        'product': product,
        'related': related,
        'cart_count': cart_items.count(),
        'cart_total': total,
    }
    return render(request, 'shop/product.html', context)


def add_to_cart(request, product_id):
    if not request.session.session_key:
        request.session.create()
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(
        session_key=request.session.session_key,
        product=product,
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    cart_items = get_cart(request)
    total = sum(item.get_total() for item in cart_items)
    return JsonResponse({
        'count': cart_items.count(),
        'total': str(total),
        'message': f'{product.name} додано до кошика!'
    })


def remove_from_cart(request, item_id):
    Cart.objects.filter(id=item_id, session_key=request.session.session_key).delete()
    return redirect('cart')


def cart_view(request):
    cart_items = get_cart(request)
    total = sum(item.get_total() for item in cart_items)
    categories = Category.objects.all()
    context = {
        'cart_items': cart_items,
        'total': total,
        'cart_count': cart_items.count(),
        'categories': categories,
        'cart_total': total,
    }
    return render(request, 'shop/cart.html', context)


def checkout(request):
    cart_items = get_cart(request)
    if not cart_items:
        return redirect('index')
    total = sum(item.get_total() for item in cart_items)
    categories = Category.objects.all()

    if request.method == 'POST':
        order = Order.objects.create(
            name=request.POST.get('name'),
            phone=request.POST.get('phone'),
            address=request.POST.get('address'),
            comment=request.POST.get('comment', ''),
            total=total,
        )
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )
        cart_items.delete()
        return redirect('order_success', order_id=order.id)

    context = {
        'cart_items': cart_items,
        'total': total,
        'cart_count': cart_items.count(),
        'categories': categories,
        'cart_total': total,
    }
    return render(request, 'shop/checkout.html', context)


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'shop/order_success.html', {
        'order': order,
        'cart_count': 0,
        'cart_total': 0,
    })
