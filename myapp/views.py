from django.shortcuts import render, redirect, get_object_or_404
from .forms import ContactForm
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Item, Category


def home_view(request):
    return render(request, 'babyproduct/home.html')

def about_us(request):
    return render(request, 'babyproduct/aboutus.html')


def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            messages.success(request, "Your message has been sent successfully.")
            return redirect('contact')
    else:
        form = ContactForm()

    return render(request, 'babyproduct/contact.html', {'form': form})



def product_list(request):
    filter_category = request.GET.get('category', '')
    items = Item.objects.all().order_by('-created_at')

    if filter_category:
        items = items.filter(category__name=filter_category)

    paginator = Paginator(items, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    return render(request, 'babyproduct/products.html', {
        'page_obj': page_obj,
        'categories': categories,
        'filter_category': filter_category,
    })

def product_detail(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    return render(request, 'babyproduct/product_detail.html', {'item': item})

# -------------------- Cart Views --------------------

def add_to_cart(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    cart = request.session.get('cart', {})
    if not isinstance(cart, dict):
        cart = {}
    item_id_str = str(item_id)

    if item_id_str in cart:
        cart[item_id_str]['quantity'] += 1
    else:
        cart[item_id_str] = {
            'name': item.title,
            'price': float(item.price),
            'quantity': 1,
            'image': item.image.url,
        }

    request.session['cart'] = cart
    messages.success(request, f"{item.title} added to cart.")
    return redirect('cart_view')

def remove_from_cart(request, item_id):
    cart = request.session.get('cart', {})
    item_id_str = str(item_id)

    if item_id_str in cart:
        del cart[item_id_str]
        request.session['cart'] = cart
        messages.success(request, "Item removed from cart.")

    return redirect('cart_view')

def update_cart(request, item_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})
        item_id_str = str(item_id)

        if item_id_str in cart:
            if quantity > 0:
                cart[item_id_str]['quantity'] = quantity
                messages.success(request, "Cart updated.")
            else:
                del cart[item_id_str]
                messages.info(request, "Item removed from cart.")

            request.session['cart'] = cart

    return redirect('cart_view')

def cart_view(request):
    cart = request.session.get('cart', {})
    total = 0
    for item in cart.values():
        item['total_price'] = item['price'] * item['quantity']  # add this
        total += item['total_price']

    discount = request.session.get('discount', 0)
    shipping = 0 if total else 0  # Free shipping here
    grand_total = total - discount + shipping

    return render(request, 'babyproduct/cart.html', {
        'cart': cart,
        'total': total,
        'discount': discount,
        'shipping': shipping,
        'grand_total': grand_total,
    })

def apply_coupon(request):
    if request.method == 'POST':
        code = request.POST.get('coupon_code')
        # Sample dummy logic
        if code == 'SAVE250':
            request.session['discount'] = 250
            messages.success(request, 'Coupon applied successfully!')
        else:
            request.session['discount'] = 0
            messages.error(request, 'Invalid coupon code.')

    return redirect('cart_view')

def cart_view(request):
    cart = request.session.get('cart', {})
    total = 0
    for item in cart.values():
        total += item['price'] * item['quantity']

    discount = request.session.get('discount', 0)
    shipping = 0 if total else 0
    grand_total = total - discount + shipping

    return render(request, 'babyproduct/cart.html', {
        'cart': cart,
        'total': total,
        'discount': discount,
        'shipping': shipping,
        'grand_total': grand_total,
    })

from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from django.shortcuts import render, redirect
from django.urls import reverse
from .forms import CheckoutForm

def get_cart_totals(user):
    # Your real cart total logic here
    return {
        'total': 2200,
        'discount': 250,
        'shipping': 0,
        'grand_total': 1950,
    }


from .forms import CheckoutForm  # your form
from decimal import Decimal
from decimal import Decimal
from django.shortcuts import render, redirect
from .forms import CheckoutForm
from .models import Order  # your order model

def checkout(request):
    cart = request.session.get('cart', {})

    total = sum(Decimal(item['price']) * item['quantity'] for item in cart.values())
    discount = 0  # Your discount logic here
    shipping = 0  # Your shipping logic here
    grand_total = total - discount + shipping

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Create order manually since form is not a ModelForm
            order = Order.objects.create(
                first_name=form.cleaned_data['first_name'],
                company_name=form.cleaned_data.get('company_name', ''),
                street_address=form.cleaned_data['street_address'],
                apartment=form.cleaned_data.get('apartment', ''),
                city=form.cleaned_data['city'],
                phone=form.cleaned_data['phone'],
                email=form.cleaned_data['email'],
                save_info=form.cleaned_data.get('save_info', False),
                payment_method=form.cleaned_data['payment_method'],
                total_amount=grand_total,
            )

            # Optionally clear cart
            request.session['cart'] = {}

            # Store order id in session (optional)
            request.session['last_order_id'] = order.id

            return redirect('order_complete', order_id=order.id)

    else:
        form = CheckoutForm()

    context = {
        'form': form,
        'cart': cart,
        'total': total,
        'discount': discount,
        'shipping': shipping,
        'grand_total': grand_total,
    }
    return render(request, 'babyproduct/checkout.html', context)

# views.py
def order_complete(request, order_id):
    return render(request, 'babyproduct/order_complete.html', {'order_id': order_id})




def products_by_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    items = Item.objects.filter(category=category).order_by('-created_at')

    paginator = Paginator(items, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    return render(request, 'babyproduct/products.html', {
        'page_obj': items,  # or use pagination if needed
        'categories': Category.objects.all(),
        'filter_category': category.name,
    })