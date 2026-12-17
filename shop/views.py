import random
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q

from .models import (
    Product, Cart, CartItem, Order, OrderItem, CATEGORY_LABELS
)


# ============================================================
#  ابزار کمکی: گرفتن یا ساختن سبد خرید
# ============================================================
def _get_or_create_cart(request):
    """
    سبد خرید را از session برمی‌گرداند یا می‌سازد.
    اگر کاربر لاگین شده و سبد مهمان داشت، سبد را به کاربر وصل می‌کند.
    """
    cart_id = request.session.get("cart_id")
    cart = None

    if cart_id:
        cart = Cart.objects.filter(id=cart_id).first()

    if not cart:
        # اگر کاربر لاگین است و سبد قبلی دارد، همان را برگردان
        if request.user.is_authenticated:
            cart = Cart.objects.filter(user=request.user).order_by("-updated_at").first()
        if not cart:
            cart = Cart.objects.create(
                user=request.user if request.user.is_authenticated else None,
                session_key=request.session.session_key or "",
            )
        request.session["cart_id"] = cart.id
    else:
        # اگر کاربر لاگین شد و سبد مهمان بود، به کاربر وصل کن
        if request.user.is_authenticated and not cart.user:
            cart.user = request.user
            cart.save()

    return cart


# ============================================================
#  صفحه اصلی
# ============================================================
def home(request):
    # ۱۰ عکس اسلایدر
    slides = [f"sa_style/d{i}.png" for i in range(1, 11)]

    # دسته‌بندی‌ها با یک عکس رندوم از محصولات همان دسته
    categories = []
    for code, label in CATEGORY_LABELS.items():
        qs = Product.objects.filter(category=code)[:30]
        imgs = [p.image_url for p in qs if p.image_url]
        cover = random.choice(imgs) if imgs else ""
        categories.append({
            "code": code,
            "label": label,
            "cover": cover,
            "count": Product.objects.filter(category=code).count(),
        })

    # محصولات پیشنهادی (۸ تای رندوم)
    featured = list(Product.objects.all().order_by("?")[:8])

    return render(request, "home.html", {
        "slides": slides,
        "categories": categories,
        "featured": featured,
        "category_labels": CATEGORY_LABELS,
    })


# ============================================================
#  لیست محصولات (با فیلتر دسته‌بندی، جستجو، مرتب‌سازی، صفحه‌بندی)
# ============================================================
def product_list(request, category=None):
    qs = Product.objects.all()
    search = request.GET.get("q", "").strip()

    if category:
        qs = qs.filter(category=category)
    if search:
        qs = qs.filter(
            Q(name__icontains=search) | Q(category__icontains=search)
        )

    # مرتب‌سازی
    sort = request.GET.get("sort", "new")
    if sort == "price_asc":
        qs = qs.order_by("price")
    elif sort == "price_desc":
        qs = qs.order_by("-price")
    else:
        qs = qs.order_by("-created_at")

    # صفحه‌بندی ساده
    try:
        page = max(1, int(request.GET.get("page", 1)))
    except (TypeError, ValueError):
        page = 1

    per_page = 12
    total = qs.count()
    start = (page - 1) * per_page
    products = qs[start:start + per_page]
    total_pages = max(1, (total + per_page - 1) // per_page)
    page_range = range(1, total_pages + 1)

    return render(request, "product_list.html", {
        "products": products,
        "category": category,
        "category_label": (
            CATEGORY_LABELS.get(category, "همه محصولات")
            if category else "همه محصولات"
        ),
        "category_labels": CATEGORY_LABELS,
        "search": search,
        "sort": sort,
        "page": page,
        "total_pages": total_pages,
        "page_range": page_range,
        "total": total,
    })


# ============================================================
#  جزئیات محصول
# ============================================================
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    related = (
        Product.objects.filter(category=product.category)
        .exclude(pk=pk)
        .order_by("?")[:4]
    )
    return render(request, "product_detail.html", {
        "product": product,
        "related": related,
        "category_labels": CATEGORY_LABELS,
    })


# ============================================================
#  افزودن به سبد خرید (با AJAX یا فرم معمولی)
# ============================================================
@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = _get_or_create_cart(request)

    # خواندن تعداد از POST (اگر از صفحه جزئیات ارسال شده باشد)
    try:
        qty = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        qty = 1
    qty = max(1, qty)

    item, created = CartItem.objects.get_or_create(
        cart=cart, product=product
    )
    if not created:
        item.quantity += qty
    else:
        item.quantity = qty
    item.save()

    # پاسخ JSON برای AJAX
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "ok": True,
            "count": cart.total_items,
            "total": int(cart.total_price),
        })

    # پاسخ معمولی
    messages.success(
        request, f"«{product.name[:40]}» به سبد اضافه شد."
    )
    return redirect(request.META.get("HTTP_REFERER", "shop:home"))


# ============================================================
#  مشاهده سبد خرید
# ============================================================
def cart_view(request):
    cart = _get_or_create_cart(request)
    return render(request, "cart.html", {"cart": cart})


# ============================================================
#  به‌روزرسانی تعداد یک آیتم در سبد (AJAX)
# ============================================================
@require_POST
def update_cart_item(request, item_id):
    cart_id = request.session.get("cart_id")
    item = get_object_or_404(CartItem, pk=item_id, cart__id=cart_id)
    cart = item.cart

    try:
        qty = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        qty = 1

    if qty <= 0:
        item.delete()
        return JsonResponse({
            "ok": True,
            "deleted": True,
            "subtotal": 0,
            "cart_total": int(cart.total_price),
            "cart_count": cart.total_items,
        })

    item.quantity = qty
    item.save()

    return JsonResponse({
        "ok": True,
        "deleted": False,
        "subtotal": int(item.subtotal),
        "cart_total": int(cart.total_price),
        "cart_count": cart.total_items,
    })


# ============================================================
#  حذف یک آیتم از سبد (AJAX)
# ============================================================
@require_POST
def remove_cart_item(request, item_id):
    cart_id = request.session.get("cart_id")
    item = get_object_or_404(CartItem, pk=item_id, cart__id=cart_id)
    cart = item.cart
    item.delete()

    return JsonResponse({
        "ok": True,
        "cart_total": int(cart.total_price),
        "cart_count": cart.total_items,
    })


# ============================================================
#  ثبت سفارش (Checkout)
# ============================================================
@login_required
def checkout(request):
    cart = _get_or_create_cart(request)

    if not cart.items.exists():
        messages.warning(request, "سبد خرید شما خالی است.")
        return redirect("shop:cart")

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        postal_code = request.POST.get("postal_code", "").strip()

        # اعتبارسنجی ساده
        errors = []
        if not full_name:
            errors.append("نام و نام خانوادگی الزامی است.")
        if not phone or not phone.isdigit() or len(phone) < 10:
            errors.append("شماره تماس معتبر نیست.")
        if not address or len(address) < 10:
            errors.append("آدرس کامل وارد کنید.")
        if not postal_code or not postal_code.isdigit() or len(postal_code) != 10:
            errors.append("کد پستی باید ۱۰ رقم باشد.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "checkout.html", {
                "cart": cart,
                "user": request.user,
                "form_data": {
                    "full_name": full_name,
                    "phone": phone,
                    "address": address,
                    "postal_code": postal_code,
                },
            })

        # ساخت سفارش
        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            phone=phone,
            address=address,
            postal_code=postal_code,
            total_price=cart.total_price,
            is_paid=False,
        )

        # انتقال آیتم‌ها به سفارش
        for item in cart.items.select_related("product"):
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                image_url=item.product.image_url,
                price=item.product.price,
                quantity=item.quantity,
            )

        # خالی کردن سبد
        cart.items.all().delete()

        messages.success(request, f"سفارش #{order.id} با موفقیت ثبت شد!")
        return redirect("shop:order_success", pk=order.id)

    # GET: نمایش فرم
    return render(request, "checkout.html", {
        "cart": cart,
        "user": request.user,
        "form_data": {
            "full_name": request.user.get_full_name(),
            "phone": request.user.phone or "",
            "address": request.user.address or "",
            "postal_code": request.user.postal_code or "",
        },
    })


# ============================================================
#  صفحه‌ی موفقیت سفارش
# ============================================================
@login_required
def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "order_success.html", {"order": order})


# ============================================================
#  تاریخچه‌ی سفارش‌های کاربر (اختیاری - اضافه شده)
# ============================================================
@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "order_history.html", {"orders": orders})