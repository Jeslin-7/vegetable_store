from django.shortcuts import render, redirect, get_object_or_404
from .models import Vegetable, Cart, Order
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

def home(request):
    query = request.GET.get('q')
    
    if query:
        vegetables = Vegetable.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )
    else:
        vegetables = Vegetable.objects.all()

    # Simple Recommendation (Show first 3 expensive items)
    recommended = Vegetable.objects.order_by('-price')[:3]

    cart_count = 0
    if request.user.is_authenticated:
        cart_count = Cart.objects.filter(user=request.user).count()

    return render(request, 'home.html', {
        'vegetables': vegetables,
        'recommended': recommended,
        'cart_count': cart_count
    })


def product_detail(request, veg_id):
    vegetable = get_object_or_404(Vegetable, id=veg_id)
    return render(request, 'product_detail.html', {'veg': vegetable})


@login_required
def add_to_cart(request, veg_id):
    vegetable = get_object_or_404(Vegetable, id=veg_id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        vegetable=vegetable
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart')


@login_required
def cart(request):
    items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in items)

    return render(request, 'cart.html', {
        'items': items,
        'total': total
    })


@login_required
def place_order(request):
    items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in items)

    for item in items:
        Order.objects.create(
            user=request.user,
            vegetable=item.vegetable,
            quantity=item.quantity,
            total_price=item.total_price()
        )

    items.delete()
    return render(request, 'payment_success.html', {'total': total})

@login_required
def increase_quantity(request, cart_id):
    item = get_object_or_404(Cart, id=cart_id, user=request.user)
    item.quantity += 1
    item.save()
    return redirect('cart')


@login_required
def decrease_quantity(request, cart_id):
    item = get_object_or_404(Cart, id=cart_id)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()
    return redirect('cart')

@login_required
def remove_from_cart(request, cart_id):
    item = get_object_or_404(Cart, id=cart_id)
    item.delete()
    return redirect('cart')


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Auto login after register
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})