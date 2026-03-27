from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.paginator import Paginator
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from config.settings import STRIPE_SECRET_KEY
from hexashop.forms import *
from hexashop.models import *
import stripe

def home(request):
    explore = Explore.objects.first()
    social_media_list = SocialMedia.objects.order_by('?')[:6]
    categories = Category.objects.all()[:3]
    left_categories = Category.objects.filter(position='left').first()
    right_categories = Category.objects.filter(position='right')
    context = {
        "explore": explore,
        "social_media": social_media_list,
        "categories": categories,
        "left_category": left_categories,
        "right_category": right_categories
    }
    return render(request, 'hexashop/index.html', context)

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(data=request.POST)
        if form.is_valid():
            user = form.save()
            return redirect("signin")
    else:
        form = SignUpForm()
    context = {
        'form': form
    }
    return render(request, 'hexashop/signup.html', context)

def signin(request):
    form = SignInForm(data=request.POST or None)
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            return redirect("home")
    context = {
        'form': form
    }
    return render(request, 'hexashop/signin.html', context)

def signout(request):
    logout(request)
    return redirect("signin")

def products(request):
    category_list = Category.objects.all()
    product_list = Product.objects.all()
    category_id = request.GET.get('category')
    if category_id:
        product_list = product_list.filter(category_id=category_id)

    sort = request.GET.get('sort')
    if sort == 'price_low':
        product_list = product_list.order_by('types__price')
    elif sort == 'price_high':
        product_list = product_list.order_by('-types__price')

    paginator = Paginator(product_list, 9)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    context = {
        "products": page_obj,
        "page_obj": page_obj,
        "current_category": category_id,
        "current_sort": sort,
        "category_list": category_list,
    }
    return render(request, 'hexashop/products.html', context)

def single_product(request, pk):
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect('signin')
        product = Product.objects.get(pk=pk)
        text = request.POST.get('text')
        if not text:
            return redirect('product', pk=pk)
        Comment.objects.create(user=request.user, product=product, text=text)
        return redirect('product', pk=pk)
    product = get_object_or_404(Product, pk=pk)
    comment = Comment.objects.filter(product=product).order_by('-created_at')
    context = {
        "product": product,
        "comments": comment
    }
    return render(request, 'hexashop/single_product.html', context)

def about(request):
    service = Service.objects.all()
    team_list = Team.objects.all()
    about_list = About.objects.first()
    context = {
        "services": service,
        "team_list": team_list,
        "about": about_list,
    }
    return render(request, 'hexashop/about.html', context)

def contact(request):
    about = About.objects.first()
    if request.method == 'POST':
        form = ContactForm(data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Xabaringiz muvaffaqiyatli yuborildi!")
            return redirect("contact")
    else:
        form = ContactForm()
    context = {
        "about": about,
        "form": form,
    }
    return render(request, 'hexashop/contact.html', context)

def basket(request):
    user = request.user if request.user.is_authenticated else None
    products = Basket.objects.filter(user=user)
    total_price = sum([item.get_total_price() for item in products])
    total_quantity = sum([item.quantity for item in products])

    if request.method == "POST":
        stripe.api_key = STRIPE_SECRET_KEY
        session = stripe.checkout.Session.create(
            line_items = [
                {
                    "price_data":{
                        "currency":"usd",
                        "product_data":{
                            "name":"Multishop products"
                        },
                        "unit_amount":int(total_price) * 100
                    },
                    "quantity":1
                }
            ],
            mode="payment",
            success_url=request.build_absolute_uri(reverse('success')),
            cancel_url=request.build_absolute_uri(reverse('cancel')),
        )
        return redirect(session.url)

    context = {
        "products":products,
        "total_price":total_price,
        "total_quantity":total_quantity,
    }
    return render(request, "hexashop/basket.html", context)

def basket_update(request,pk):
    product = get_object_or_404(Basket, pk=pk)
    if request.method == "POST":
        action = request.POST.get('action')
        if action == "+":
            product.quantity += 1
        elif action == "-":
            if product.quantity > 1:
                product.quantity -= 1
            else:
                product.delete()
                return redirect('basket')
        product.save()
    return redirect('basket')

def basket_remove(request,pk):
    product = Basket.objects.get(pk=pk)
    product.delete()
    return redirect('basket')

def basket_add(request,pk):
    user = request.user if request.user.is_authenticated else None
    product = Product.objects.get(pk=pk)
    quantity_raw = request.POST.get('quantity') or request.GET.get('quantity') or 1
    quantity = int(quantity_raw)
    basket, created = Basket.objects.get_or_create(product=product,user=user)
    if not created:
        basket.quantity += quantity
    else:
        basket.quantity = quantity
    basket.save()
    next_page = request.META.get("HTTP_REFERER",'home')
    return redirect(next_page)

def success(request):
    Basket.objects.filter(user=request.user).delete()
    return render(request,"hexashop/success.html")

def cancel(request):
    return render(request,"hexashop/cancel.html")

def likes(request):
    user = request.user if request.user.is_authenticated else None
    products = Like.objects.filter(user=user)
    like_list = [item.product for item in products]
    context = {
        "products": like_list,
    }
    return render(request, 'hexashop/likes.html', context)

def like_toggle(request, pk):
    user = request.user if request.user.is_authenticated else None
    product = Product.objects.get(pk=pk)
    if product:
        likes = Like.objects.filter(user=user, product=product)
        if product in [like.product for like in likes]:
            liked_product = Like.objects.filter(user=user, product=product)
            liked_product.delete()
        else:
            Like.objects.create(user=user, product=product)
    next_page = request.META.get("HTTP_REFERER",'home')
    return redirect(next_page)
