import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models
from django.db.models import Case, DecimalField, F, Value, When
from django.utils import timezone


def validate_product_image_content(uploaded_file):
    header = uploaded_file.read(12)
    uploaded_file.seek(0)
    valid_image = (
        header.startswith(b"\xff\xd8\xff")
        or header.startswith(b"\x89PNG\r\n\x1a\n")
        or header.startswith((b"GIF87a", b"GIF89a"))
        or (header.startswith(b"RIFF") and header[8:12] == b"WEBP")
    )
    if not valid_image:
        raise ValidationError("Tanlangan fayl haqiqiy rasm emas.")


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nomi")
    description = models.TextField(blank=True, verbose_name="Tavsifi")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"

    def __str__(self):
        return self.name


class Branch(models.Model):
    name = models.CharField(max_length=120, verbose_name="Filial nomi")
    address = models.CharField(max_length=255, verbose_name="Manzil")
    phone = models.CharField(max_length=30, blank=True, verbose_name="Telefon raqami")
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        verbose_name="Kenglik",
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        verbose_name="Uzunlik",
    )
    working_hours = models.CharField(
        max_length=120,
        blank=True,
        verbose_name="Ish vaqti",
    )
    is_active = models.BooleanField(default=True, verbose_name="Faol")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Filial"
        verbose_name_plural = "Filiallar"

    def __str__(self):
        return self.name


class CustomerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_profile",
        verbose_name="Foydalanuvchi",
    )
    customer_name = models.CharField(max_length=120, verbose_name="Ism-familiya")
    phone = models.CharField(max_length=30, blank=True, verbose_name="Telefon raqami")
    email = models.EmailField(blank=True, verbose_name="Email")
    address = models.TextField(blank=True, verbose_name="Yetkazib berish manzili")
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name="Kenglik",
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name="Uzunlik",
    )

    class Meta:
        verbose_name = "Mijoz ma’lumoti"
        verbose_name_plural = "Mijoz ma’lumotlari"

    def __str__(self):
        return self.customer_name


class SupportMessage(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Yangi"
        IN_PROGRESS = "in_progress", "Ko‘rib chiqilmoqda"
        ANSWERED = "answered", "Javob berildi"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="support_messages",
        verbose_name="Foydalanuvchi",
    )
    subject = models.CharField(max_length=180, verbose_name="Mavzu")
    message = models.TextField(verbose_name="Muammo haqida")
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name="Holati",
    )
    admin_reply = models.TextField(blank=True, verbose_name="Admin javobi")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yuborilgan vaqt")
    answered_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Javob berilgan vaqt",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Admin bilan bog‘lanish"
        verbose_name_plural = "Admin bilan bog‘lanishlar"

    def __str__(self):
        return f"{self.user.username} — {self.subject}"


class ProductQuerySet(models.QuerySet):
    def with_current_price(self):
        return self.annotate(
            _current_price=Case(
                When(discount_price__lt=F("price"), then=F("discount_price")),
                default=F("price"),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            )
        )


class Product(models.Model):
    class QualityTier(models.TextChoices):
        BUDGET = "budget", "Hamyonbop"
        BALANCED = "balanced", "Muvozanatli"
        PREMIUM = "premium", "Sifatga urg‘u"

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Kategoriya",
    )
    name = models.CharField(max_length=180, verbose_name="Nomi")
    description = models.TextField(blank=True, verbose_name="Tavsifi")
    use_cases = models.CharField(
        max_length=240,
        blank=True,
        verbose_name="Qanday holatda kerak bo‘ladi?",
        help_text="Misol: maktab, sayohat, sovg‘a. So‘zlarni vergul bilan ajrating.",
    )
    quality_tier = models.CharField(
        max_length=12,
        choices=QualityTier.choices,
        default=QualityTier.BALANCED,
        verbose_name="Tavsiya darajasi",
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Narxi (so'm)",
    )
    discount_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
        verbose_name="Chegirmadagi narx (ixtiyoriy)",
        help_text="Chegirma bo‘lmasa bo‘sh qoldiring. Chegirma narxi oddiy narxdan past bo‘lishi kerak.",
    )
    image_url = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="Rasm manzili yoki lokal yo‘li",
        help_text="Internetdagi URL yoki /static/root/products/rasm.png ko‘rinishidagi lokal yo‘l.",
    )
    uploaded_image = models.FileField(
        upload_to="products/",
        blank=True,
        validators=[
            FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"]),
            validate_product_image_content,
        ],
        verbose_name="Kompyuterdan rasm yuklash",
        help_text="JPG, PNG, GIF yoki WEBP formatidagi rasm tanlang.",
    )
    stock = models.PositiveIntegerField(default=0, verbose_name="Ombordagi soni")
    is_active = models.BooleanField(default=True, verbose_name="Saytda ko‘rsatilsin")
    created_at = models.DateTimeField(auto_now_add=True)
    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"
        permissions = [
            ("change_product_stock", "Mahsulot ombor qoldig‘ini o‘zgartira oladi"),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.discount_price is not None and self.discount_price >= self.price:
            raise ValidationError({
                "discount_price": "Chegirmadagi narx oddiy narxdan past bo‘lishi kerak."
            })

    @property
    def current_price(self):
        if self.discount_price is not None and self.discount_price < self.price:
            return self.discount_price
        return self.price

    @property
    def has_discount(self):
        return self.discount_price is not None and self.discount_price < self.price

    @property
    def display_image_url(self):
        if self.uploaded_image:
            return self.uploaded_image.url
        return self.image_url

    def save(self, *args, **kwargs):
        previous_stock = None
        if self.pk:
            previous_stock = (
                Product.objects.filter(pk=self.pk)
                .values_list("stock", flat=True)
                .first()
            )
        is_new = previous_stock is None
        update_fields = kwargs.get("update_fields")
        stock_was_saved = update_fields is None or "stock" in update_fields
        super().save(*args, **kwargs)
        if is_new or (stock_was_saved and previous_stock != self.stock):
            StockHistory.objects.create(
                product=self,
                product_name=self.name,
                previous_stock=previous_stock,
                new_stock=self.stock,
                changed_by=getattr(self, "_stock_changed_by", None),
                note=getattr(
                    self,
                    "_stock_change_note",
                    "Mahsulot yaratildi" if is_new else "Mahsulot qoldig‘i yangilandi",
                ),
            )


class StockHistory(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        related_name="stock_history",
        null=True,
        blank=True,
        verbose_name="Mahsulot",
    )
    product_name = models.CharField(max_length=180, verbose_name="Mahsulot nomi")
    previous_stock = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Oldingi qoldiq",
    )
    new_stock = models.PositiveIntegerField(verbose_name="Yangi qoldiq")
    changed_at = models.DateTimeField(default=timezone.now, verbose_name="O‘zgargan vaqt")
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="O‘zgartirgan xodim",
    )
    note = models.CharField(max_length=200, blank=True, verbose_name="Izoh")

    class Meta:
        ordering = ["-changed_at"]
        verbose_name = "Ombor harakati"
        verbose_name_plural = "Ombor harakatlari"

    @property
    def difference(self):
        if self.previous_stock is None:
            return self.new_stock
        return self.new_stock - self.previous_stock

    def __str__(self):
        return f"{self.product_name} — {self.new_stock} dona"


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Yangi"
        PROCESSING = "processing", "Tayyorlanmoqda"
        SENT = "sent", "Yo‘lda"
        COMPLETED = "completed", "Yetkazildi"
        CANCELLED = "cancelled", "Bekor qilindi"

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Naqd pul — yetkazilganda"
        CARD_ON_DELIVERY = "card_on_delivery", "Bank kartasi — kuryerda terminal bo‘lsa"
        CLICK_PAYME = "click_payme", "Click / Payme — operator to‘lov havolasini yuboradi"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "To‘lov kutilmoqda"
        PAID = "paid", "To‘langan"
        REFUNDED = "refunded", "Pul qaytarilgan"

    customer_name = models.CharField(max_length=120, verbose_name="Mijoz ismi")
    phone = models.CharField(max_length=30, verbose_name="Telefon raqami")
    address = models.TextField(verbose_name="Yetkazib berish manzili")
    branch = models.ForeignKey(
        "Branch",
        on_delete=models.SET_NULL,
        related_name="orders",
        null=True,
        blank=True,
        verbose_name="Tanlangan filial",
    )
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name="Xaritadagi kenglik",
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        verbose_name="Xaritadagi uzunlik",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="orders",
        blank=True,
        null=True,
        verbose_name="Foydalanuvchi",
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NEW, verbose_name="Holati"
    )
    payment_method = models.CharField(
        max_length=24,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH,
        verbose_name="To‘lov usuli",
    )
    payment_status = models.CharField(
        max_length=12,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        verbose_name="To‘lov holati",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqt")
    review_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"

    def __str__(self):
        return f"Buyurtma #{self.pk} — {self.customer_name}"

    def save(self, *args, **kwargs):
        previous_status = None
        if self.pk:
            previous_status = (
                Order.objects.filter(pk=self.pk)
                .values_list("status", flat=True)
                .first()
            )
        is_new = previous_status is None
        super().save(*args, **kwargs)
        update_fields = kwargs.get("update_fields")
        status_was_saved = update_fields is None or "status" in update_fields
        if is_new or (status_was_saved and previous_status != self.status):
            OrderStatusHistory.objects.create(
                order=self,
                status=self.status,
                changed_by=getattr(self, "_status_changed_by", None),
                note="Buyurtma yaratildi" if is_new else "",
            )

    @property
    def total(self):
        return sum((item.unit_price * item.quantity for item in self.items.all()), start=0)


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="status_history",
        verbose_name="Buyurtma",
    )
    status = models.CharField(
        max_length=20,
        choices=Order.Status.choices,
        verbose_name="Yangi holat",
    )
    changed_at = models.DateTimeField(
        default=timezone.now,
        verbose_name="O‘zgargan vaqt",
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="O‘zgartirgan xodim",
    )
    note = models.CharField(max_length=200, blank=True, verbose_name="Izoh")

    class Meta:
        ordering = ["-changed_at"]
        verbose_name = "Buyurtma holati tarixi"
        verbose_name_plural = "Buyurtma holati tarixi"

    def __str__(self):
        return f"{self.order} — {self.get_status_display()}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    product_name = models.CharField(max_length=180, verbose_name="Mahsulot nomi")
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Buyurtma paytidagi narx",
    )
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)], verbose_name="Miqdori"
    )

    class Meta:
        verbose_name = "Buyurtma mahsuloti"
        verbose_name_plural = "Buyurtma mahsulotlari"

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"


class ProductReview(models.Model):
    class Rating(models.IntegerChoices):
        ONE = 1, "1 — Yoqmadi"
        TWO = 2, "2 — Kutilganidek emas"
        THREE = 3, "3 — Yaxshi"
        FOUR = 4, "4 — Juda yaxshi"
        FIVE = 5, "5 — A’lo"

    order_item = models.OneToOneField(
        OrderItem,
        on_delete=models.CASCADE,
        related_name="review",
        verbose_name="Buyurtma mahsuloti",
    )
    rating = models.PositiveSmallIntegerField(choices=Rating.choices, verbose_name="Baho")
    usage_note = models.CharField(
        max_length=300,
        verbose_name="Qanday foydasi tegdi?",
        help_text="Mahsulotni nima uchun ishlatganingizni qisqacha yozing.",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yozilgan vaqt")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Xaridor fikri"
        verbose_name_plural = "Xaridor fikrlari"

    def __str__(self):
        return f"{self.order_item.product_name} — {self.get_rating_display()}"


class ProductComment(models.Model):
    class Rating(models.IntegerChoices):
        ONE = 1, "1 — Yoqmadi"
        TWO = 2, "2 — Kutilganidek emas"
        THREE = 3, "3 — Yaxshi"
        FOUR = 4, "4 — Juda yaxshi"
        FIVE = 5, "5 — A’lo"

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="public_comments",
        verbose_name="Mahsulot",
    )
    name = models.CharField(max_length=100, blank=True, verbose_name="Ism")
    rating = models.PositiveSmallIntegerField(
        choices=Rating.choices,
        verbose_name="Baho",
    )
    comment = models.CharField(
        max_length=500,
        verbose_name="Izoh",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yozilgan vaqt")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Ochiq mahsulot izohi"
        verbose_name_plural = "Ochiq mahsulot izohlari"

    def __str__(self):
        return f"{self.product.name} — {self.name or 'Mehmon'}"
