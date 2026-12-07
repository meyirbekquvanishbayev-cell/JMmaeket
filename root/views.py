from decimal import Decimal

from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    CheckoutForm,
    MatcherForm,
    ProductCommentForm,
    ProductReviewForm,
    RegistrationForm,
    SupportMessageForm,
)
from .models import (
    Category,
    Branch,
    CustomerProfile,
    Order,
    OrderItem,
    Product,
    ProductComment,
    ProductReview,
    SupportMessage,
)


def _cart_data(request):
    """Return current cart rows and total. The session stores only product IDs and quantities."""
    cart = request.session.get("cart", {})
    product_ids = [int(product_id) for product_id in cart if str(product_id).isdigit()]
    products = Product.objects.with_current_price().filter(
        pk__in=product_ids, is_active=True
    ).select_related("category")
    rows = []
    total = Decimal("0.00")
    for product in products:
        quantity = max(0, int(cart.get(str(product.pk), 0)))
        if quantity == 0:
            continue
        line_total = product.current_price * quantity
        rows.append({"product": product, "quantity": quantity, "line_total": line_total})
        total += line_total
    return rows, total


def home(request):
    products = Product.objects.with_current_price().filter(
        is_active=True
    ).select_related("category").annotate(
        public_comment_count=Count("public_comments", distinct=True)
    )[:8]
    categories = Category.objects.all()
    return render(request, "root/home.html", {"products": products, "categories": categories})


def register(request):
    if request.user.is_authenticated:
        return redirect("profile")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        CustomerProfile.objects.update_or_create(
            user=user,
            defaults={
                "customer_name": user.username,
                "phone": form.cleaned_data["phone"],
                "email": form.cleaned_data["email"],
            },
        )
        auth_login(request, user)
        messages.success(request, "Hisobingiz yaratildi. Endi buyurtmalaringizni profilingizda ko‘rasiz.")
        return redirect("profile")
    return render(request, "root/register.html", {"form": form})


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user).prefetch_related(
        "items__review",
        "items__product",
    )
    support_messages = request.user.support_messages.all()
    support_form = SupportMessageForm(request.POST or None)
    if request.method == "POST" and support_form.is_valid():
        support = support_form.save(commit=False)
        support.user = request.user
        support.save()
        messages.success(request, "Admin xabaringiz qabul qilindi. Javob profilingizda ko‘rinadi.")
        return redirect("profile")
    return render(request, "root/profile.html", {
        "orders": orders,
        "support_messages": support_messages,
        "support_form": support_form,
    })


def product_list(request):
    products = Product.objects.with_current_price().filter(
        is_active=True
    ).select_related("category").annotate(
        public_comment_count=Count("public_comments", distinct=True)
    )
    categories = Category.objects.all()
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")
    sort = request.GET.get("sort", "newest")
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_id.isdigit():
        products = products.filter(category_id=category_id)
    if sort == "price_asc":
        products = products.order_by("_current_price", "name")
    elif sort == "price_desc":
        products = products.order_by("-_current_price", "name")
    else:
        products = products.order_by("-created_at")
    return render(request, "root/product_list.html", {
        "products": products,
        "categories": categories,
        "query": query,
        "selected_category": category_id,
        "selected_sort": sort,
    })


def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk, is_active=True)
    reviews = ProductReview.objects.filter(
        order_item__product=product,
        order_item__order__status=Order.Status.COMPLETED,
    ).select_related("order_item__order")[:6]
    public_comments = ProductComment.objects.filter(product=product)
    initial_name = ""
    if request.user.is_authenticated:
        initial_name = request.user.get_full_name().strip() or request.user.username
    public_comment_form = ProductCommentForm(
        request.POST or None,
        initial={"name": initial_name},
    )
    if request.method == "POST" and public_comment_form.is_valid():
        comment = public_comment_form.save(commit=False)
        comment.product = product
        if request.user.is_authenticated and not comment.name:
            comment.name = request.user.username
        comment.save()
        messages.success(request, "Izohingiz mahsulot sahifasiga qo‘shildi.")
        return redirect("product_detail", pk=product.pk)

    return render(request, "root/product_detail.html", {
        "product": product,
        "reviews": reviews,
        "public_comments": public_comments,
        "public_comment_form": public_comment_form,
    })


def product_matcher(request):
    form = MatcherForm(request.POST or None)
    recommendations = []
    matched_purpose = ""
    if request.method == "POST" and form.is_valid():
        purpose = form.cleaned_data["purpose"].strip()
        budget = form.cleaned_data["budget"]
        category = form.cleaned_data["category"]
        selected_priority = form.cleaned_data["priority"]
        candidates = Product.objects.with_current_price().filter(
            is_active=True, stock__gt=0, _current_price__lte=budget
        ).select_related("category")
        if category:
            candidates = candidates.filter(category=category)

        ignored_words = {"uchun", "kerak", "menga", "bilan", "olish", "qidiryapman"}
        words = [word.strip(".,!?;:").lower() for word in purpose.split()]
        words = [word for word in words if len(word) >= 3 and word not in ignored_words][:5]
        if words:
            purpose_query = Q()
            for word in words:
                purpose_query |= (
                    Q(name__icontains=word)
                    | Q(description__icontains=word)
                    | Q(use_cases__icontains=word)
                    | Q(category__name__icontains=word)
                )
            candidates = candidates.filter(purpose_query)

        candidate_list = list(candidates)
        matched_purpose = purpose
        if candidate_list:
            cheapest = min(candidate_list, key=lambda product: (product.current_price, product.name))
            balanced = sorted(
                candidate_list,
                key=lambda product: (
                    product.quality_tier != Product.QualityTier.BALANCED,
                    product.current_price,
                ),
            )
            premium = sorted(
                candidate_list,
                key=lambda product: (
                    product.quality_tier != Product.QualityTier.PREMIUM,
                    product.current_price,
                ),
            )
            choices = [
                ("budget", "Eng hamyonbop", "Byudjet ichidagi eng arzon mos mahsulot."),
                ("balanced", "Narx va sifat muvozanati", "Do‘kon belgilagan muvozanatli mahsulot darajasi."),
                ("premium", "Yuqoriroq sifat darajasi", "Do‘kon sifat darajasi yuqoriroq deb belgilagan mahsulot."),
            ]
            selected_products = set()
            for priority, title, reason in choices:
                ordered = (
                    [cheapest]
                    if priority == "budget"
                    else balanced if priority == "balanced" else premium
                )
                product = next((item for item in ordered if item.pk not in selected_products), None)
                if product:
                    selected_products.add(product.pk)
                    recommendations.append({
                        "product": product,
                        "title": title,
                        "reason": reason,
                        "is_primary": priority == selected_priority,
                    })
            if not any(item["is_primary"] for item in recommendations) and recommendations:
                recommendations[0]["is_primary"] = True

    return render(request, "root/matcher.html", {
        "form": form,
        "recommendations": recommendations,
        "matched_purpose": matched_purpose,
    })


def cart_detail(request):
    rows, total = _cart_data(request)
    return render(request, "root/cart.html", {"cart_rows": rows, "cart_total": total})


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    cart = request.session.get("cart", {})
    current_quantity = int(cart.get(str(product.pk), 0))
    if product.stock < 1:
        messages.error(request, "Bu mahsulot hozirda qolmagan.")
    elif current_quantity >= product.stock:
        messages.warning(request, "Savatda ombordagi barcha mahsulotlar bor.")
    else:
        cart[str(product.pk)] = current_quantity + 1
        request.session["cart"] = cart
        messages.success(request, "Mahsulot savatga qo‘shildi.")
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("cart")


@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    cart = request.session.get("cart", {})
    raw_quantity = request.POST.get("quantity", "1")
    try:
        quantity = int(raw_quantity)
    except (TypeError, ValueError):
        quantity = 1
    if quantity <= 0:
        cart.pop(str(product.pk), None)
        messages.info(request, "Mahsulot savatdan olib tashlandi.")
    elif quantity > product.stock:
        cart[str(product.pk)] = product.stock
        messages.warning(request, f"Omborda {product.stock} dona bor, miqdor shunga moslandi.")
    else:
        cart[str(product.pk)] = quantity
        messages.success(request, "Savat yangilandi.")
    request.session["cart"] = cart
    return redirect("cart")


@require_POST
def cart_remove(request, pk):
    cart = request.session.get("cart", {})
    cart.pop(str(pk), None)
    request.session["cart"] = cart
    messages.info(request, "Mahsulot savatdan olib tashlandi.")
    return redirect("cart")


def checkout(request):
    cart_rows, cart_total = _cart_data(request)
    if not cart_rows:
        messages.info(request, "Buyurtma berish uchun avval savatga mahsulot qo‘shing.")
        return redirect("products")

    form = CheckoutForm(
        request.POST or None,
        user=request.user if request.user.is_authenticated else None,
    )
    if request.method == "POST" and form.is_valid():
        cart = request.session.get("cart", {})
        try:
            with transaction.atomic():
                product_ids = [int(key) for key in cart if str(key).isdigit()]
                locked_products = Product.objects.select_for_update().filter(
                    pk__in=product_ids, is_active=True
                )
                products_by_id = {str(product.pk): product for product in locked_products}
                order_lines = []
                for product_id, raw_quantity in cart.items():
                    if not str(product_id).isdigit():
                        continue
                    quantity = int(raw_quantity)
                    product = products_by_id.get(str(product_id))
                    if not product or quantity < 1 or product.stock < quantity:
                        raise ValueError("Savatdagi mahsulotlardan biri qolmagan yoki yetarli emas. Savatni tekshiring.")
                    order_lines.append((product, quantity))

                order = form.save(commit=False)
                if request.user.is_authenticated:
                    order.user = request.user
                    CustomerProfile.objects.update_or_create(
                        user=request.user,
                        defaults={
                            "customer_name": order.customer_name,
                            "phone": order.phone,
                            "address": order.address,
                            "latitude": order.latitude,
                            "longitude": order.longitude,
                        },
                    )
                order.save()
                for product, quantity in order_lines:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        unit_price=product.current_price,
                        quantity=quantity,
                    )
                    product.stock -= quantity
                    product._stock_change_note = f"Buyurtma #{order.pk} uchun sotildi"
                    product.save(update_fields=["stock"])
        except ValueError as error:
            messages.error(request, str(error))
            return redirect("cart")

        request.session["cart"] = {}
        return redirect("order_success", review_key=order.review_key)

    return render(request, "root/checkout.html", {
        "form": form,
        "cart_rows": cart_rows,
        "cart_total": cart_total,
        "branches": Branch.objects.filter(is_active=True),
    })


def order_success(request, review_key):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product", "items__review"),
        review_key=review_key,
    )
    form = ProductReviewForm()
    form_item_id = None
    if request.method == "POST":
        if order.status != Order.Status.COMPLETED:
            messages.info(request, "Fikr qoldirish uchun buyurtma yetkazilgan bo‘lishi kerak.")
            return redirect("order_success", review_key=order.review_key)
        item = get_object_or_404(OrderItem, pk=request.POST.get("item_id"), order=order)
        form_item_id = item.pk
        existing_review = ProductReview.objects.filter(order_item=item).first()
        form = ProductReviewForm(request.POST, instance=existing_review)
        if form.is_valid():
            review = form.save(commit=False)
            review.order_item = item
            review.save()
            messages.success(request, "Fikringiz uchun rahmat! U mahsulot sahifasida ko‘rinadi.")
            return redirect("order_success", review_key=order.review_key)
    reviews_by_item = {
        review.order_item_id: review
        for review in ProductReview.objects.filter(order_item__order=order)
    }
    review_rows = []
    if order.status == Order.Status.COMPLETED:
        for item in order.items.all():
            existing_review = reviews_by_item.get(item.pk)
            item_form = form if item.pk == form_item_id else ProductReviewForm(instance=existing_review)
            review_rows.append({"item": item, "form": item_form, "review": existing_review})
    return render(request, "root/order_success.html", {
        "order": order,
        "review_rows": review_rows,
    })
