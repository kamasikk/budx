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
    query = request.GET.get('q', '')
    all_products = Product.objects.filter(available=True)
    if query:
        all_products = all_products.filter(name__icontains=query)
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
def search(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(available=True)
    if query:
        products = products.filter(name__icontains=query)
    categories = Category.objects.all()
    cart_items = get_cart(request)
    total = sum(item.get_total() for item in cart_items)
    context = {
        'products': products,
        'query': query,
        'categories': categories,
        'cart_count': cart_items.count(),
        'cart_total': total,
    }
    if request.GET.get('ajax'):
        from django.http import JsonResponse
        data = [{'name': p.name, 'slug': p.slug, 'price': str(p.price), 'emoji': p.emoji} for p in products[:6]]
        return JsonResponse({'products': data})
    return render(request, 'shop/search.html', context)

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
    reviews = product.reviews.all()

    if request.method == 'POST':
        from .models import Review
        Review.objects.create(
            product=product,
            name=request.POST.get('name'),
            rating=int(request.POST.get('rating', 5)),
            text=request.POST.get('text'),
        )
        return redirect('product_detail', slug=slug)

    context = {
        'product': product,
        'related': related,
        'reviews': reviews,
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
            from django.core.mail import send_mail
            from django.conf import settings as django_settings
            items_text = '\n'.join([f'{i.product.name} x{i.quantity} = {i.get_total()} грн' for i in cart_items])
            send_mail(
                f'Нове замовлення #{order.id}',
                f'Замовлення від {order.name}\nТелефон: {order.phone}\nАдреса: {order.address}\n\nТовари:\n{items_text}\n\nСума: {order.total} грн',
                django_settings.EMAIL_HOST_USER,
                [django_settings.NOTIFY_EMAIL],
                fail_silently=True,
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
