from datetime import date, timedelta
import csv
from datetime import date, timedelta
from decimal import Decimal
from io import StringIO

from django.contrib import admin, messages
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.http import HttpResponseRedirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html

from .models import (
    Branch,
    Category,
    CustomerProfile,
    Order,
    OrderItem,
    OrderStatusHistory,
    Product,
    ProductComment,
    ProductReview,
    StockHistory,
    SupportMessage,
)


LOW_STOCK_THRESHOLD = 5


class JMmarketAdminSite(admin.AdminSite):
    site_header = "JMmarket — boshqaruv paneli"
    site_title = "JMmarket boshqaruvi"
    index_title = "Do‘kon ma’lumotlarini boshqarish"
    index_template = "admin/index.html"

    def get_urls(self):
        return [
            path(
                "sales-report/",
                self.admin_view(self.sales_report_view),
                name="sales-report",
            ),
        ] + super().get_urls()

    def index(self, request, extra_context=None):
        today = timezone.localdate()
        start = today - timedelta(days=29)
        can_view_orders = request.user.has_perm("root.view_order")
        can_view_products = request.user.has_perm("root.view_product")
        paid_orders = Order.objects.filter(
            status=Order.Status.COMPLETED,
            payment_status=Order.PaymentStatus.PAID,
        )
        context = {
            "product_count": Product.objects.filter(is_active=True).count() if can_view_products else None,
            "new_order_count": Order.objects.filter(status=Order.Status.NEW).count() if can_view_orders else None,
            "registered_customer_count": User.objects.filter(
                is_staff=False,
                is_superuser=False,
            ).count(),
            "registered_customers": User.objects.filter(
                is_staff=False,
                is_superuser=False,
            ).select_related("customer_profile").annotate(
                registered_order_count=Count("orders", distinct=True)
            ).order_by("-date_joined")[:10],
            "registered_customers_url": reverse("admin:auth_user_changelist"),
            "low_stock_products": Product.objects.filter(
                is_active=True, stock__lte=LOW_STOCK_THRESHOLD
            ).select_related("category").order_by("stock", "name")[:10] if can_view_products else [],
            "inventory_products": Product.objects.filter(is_active=True)
            .select_related("category").order_by("name")[:30] if can_view_products else [],
            "stock_history_url": reverse("admin:root_stockhistory_changelist"),
            "out_of_stock_count": Product.objects.filter(is_active=True, stock=0).count() if can_view_products else None,
            "today_revenue": self._revenue(paid_orders.filter(created_at__date=today)) if can_view_orders else None,
            "month_revenue": self._revenue(
                paid_orders.filter(created_at__date__gte=start, created_at__date__lte=today)
            ) if can_view_orders else None,
            "sales_report_url": reverse("admin:sales-report"),
            "can_view_orders": can_view_orders,
            "can_view_products": can_view_products,
        }
        context.update(extra_context or {})
        return super().index(request, context)

    @staticmethod
    def _revenue(orders):
        total = orders.aggregate(
            total=Sum(
                ExpressionWrapper(
                    F("items__unit_price") * F("items__quantity"),
                    output_field=DecimalField(max_digits=18, decimal_places=2),
                )
            )
        )["total"]
        return total or Decimal("0")

    def sales_report_view(self, request):
        if not request.user.has_perm("root.view_order"):
            messages.error(request, "Sotuv hisobotini ko‘rish uchun buyurtmalar ruxsati kerak.")
            return HttpResponseRedirect(reverse("admin:index"))
        today = timezone.localdate()
        try:
            end_date = date.fromisoformat(request.GET.get("end", today.isoformat()))
            start_date = date.fromisoformat(
                request.GET.get("start", (today - timedelta(days=29)).isoformat())
            )
        except ValueError:
            messages.error(request, "Sanani YYYY-MM-DD ko‘rinishida kiriting.")
            return HttpResponseRedirect(reverse("admin:sales-report"))
        if start_date > end_date:
            messages.error(request, "Boshlanish sanasi tugash sanasidan keyin bo‘lishi mumkin emas.")
            return HttpResponseRedirect(reverse("admin:sales-report"))
        if (end_date - start_date).days > 365:
            messages.error(request, "Bir martada ko‘pi bilan 366 kunlik hisobot ko‘rish mumkin.")
            return HttpResponseRedirect(reverse("admin:sales-report"))

        orders = Order.objects.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date,
        )
        paid_delivered = orders.filter(
            status=Order.Status.COMPLETED,
            payment_status=Order.PaymentStatus.PAID,
        )
        top_products = (
            OrderItem.objects.filter(order__in=paid_delivered)
            .values("product_name")
            .annotate(
                quantity_sold=Sum("quantity"),
                revenue=Sum(
                    ExpressionWrapper(
                        F("unit_price") * F("quantity"),
                        output_field=DecimalField(max_digits=18, decimal_places=2),
                    )
                ),
            )
            .order_by("-quantity_sold", "product_name")[:10]
        )
        daily_totals = {
            entry["day"]: entry
            for entry in paid_delivered.annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(
                orders=Count("pk", distinct=True),
                revenue=Sum(
                    ExpressionWrapper(
                        F("items__unit_price") * F("items__quantity"),
                        output_field=DecimalField(max_digits=18, decimal_places=2),
                    )
                ),
            )
        }
        daily_sales = []
        cursor = start_date
        while cursor <= end_date:
            day_total = daily_totals.get(cursor, {})
            daily_sales.append({
                "date": cursor,
                "orders": day_total.get("orders", 0),
                "revenue": day_total.get("revenue") or Decimal("0"),
            })
            cursor += timedelta(days=1)

        context = {
            **self.each_context(request),
            "title": "Sotuv hisoboti",
            "start_date": start_date,
            "end_date": end_date,
            "order_count": orders.count(),
            "delivered_count": orders.filter(status=Order.Status.COMPLETED).count(),
            "paid_count": paid_delivered.count(),
            "revenue": self._revenue(paid_delivered),
            "top_products": top_products,
            "daily_sales": daily_sales,
        }
        return TemplateResponse(request, "admin/sales_report.html", context)


admin_site = JMmarketAdminSite(name="admin")
admin_site.register(Group, GroupAdmin)


class JMmarketUserAdmin(UserAdmin):
    list_display = (
        "username",
        "customer_name",
        "email",
        "customer_phone",
        "customer_address",
        "order_count",
        "is_active",
        "date_joined",
        "last_login",
    )
    list_filter = ("is_active", "is_staff", "date_joined", "last_login")
    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
        "customer_profile__customer_name",
        "customer_profile__phone",
    )
    list_select_related = ("customer_profile",)
    ordering = ("-date_joined",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _order_count=Count("orders", distinct=True)
        )

    @admin.display(description="Ism-familiya")
    def customer_name(self, obj):
        profile = getattr(obj, "customer_profile", None)
        if profile:
            return profile.customer_name
        full_name = obj.get_full_name().strip()
        return full_name or "Ko‘rsatilmagan"

    @admin.display(description="Telefon")
    def customer_phone(self, obj):
        profile = getattr(obj, "customer_profile", None)
        return profile.phone if profile and profile.phone else "Kiritilmagan"

    @admin.display(description="Buyurtmalar", ordering="_order_count")
    def order_count(self, obj):
        return obj._order_count

    @admin.display(description="Manzil")
    def customer_address(self, obj):
        profile = getattr(obj, "customer_profile", None)
        return profile.address if profile and profile.address else "Kiritilmagan"


admin_site.register(User, JMmarketUserAdmin)


@admin.register(Branch, site=admin_site)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "phone", "working_hours", "is_active", "map_link")
    list_filter = ("is_active",)
    search_fields = ("name", "address", "phone")
    fieldsets = (
        ("Filial haqida", {
            "fields": ("name", "address", "phone", "working_hours", "is_active"),
        }),
        ("Xarita koordinatalari", {
            "fields": ("latitude", "longitude", "map_link"),
            "description": "Kenglik va uzunlikni xaritadagi nuqtadan olishingiz mumkin.",
        }),
    )
    readonly_fields = ("map_link",)

    @admin.display(description="Xarita")
    def map_link(self, obj):
        if obj.pk is None:
            return "Saqlangach xarita havolasi chiqadi"
        return format_html(
            '<a href="https://www.openstreetmap.org/?mlat={}&mlon={}#map=16/{}/{}" target="_blank" rel="noopener noreferrer">Xaritada ochish</a>',
            obj.latitude,
            obj.longitude,
            obj.latitude,
            obj.longitude,
        )


@admin.register(Category, site=admin_site)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "product_count", "created_at")
    search_fields = ("name",)
    readonly_fields = ("created_at",)
    fieldsets = (
        ("Kategoriya haqida", {
            "fields": ("name", "description"),
            "description": "Mahsulotlarni guruhlash uchun kategoriya nomini kiriting.",
        }),
        ("Qo‘shimcha ma’lumot", {"fields": ("created_at",), "classes": ("collapse",)}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(product_count=Count("products"))

    @admin.display(description="Mahsulotlar soni")
    def product_count(self, obj):
        return obj.product_count


@admin.register(CustomerProfile, site=admin_site)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "phone", "email", "user", "map_link")
    search_fields = ("customer_name", "phone", "email", "user__username")
    list_select_related = ("user",)

    @admin.display(description="Xarita")
    def map_link(self, obj):
        if obj.latitude is None or obj.longitude is None:
            return "Belgilanmagan"
        return format_html(
            '<a href="https://www.openstreetmap.org/?mlat={}&mlon={}#map=16/{}/{}" target="_blank" rel="noopener noreferrer">Xaritada ochish</a>',
            obj.latitude,
            obj.longitude,
            obj.latitude,
            obj.longitude,
        )


class LowStockFilter(admin.SimpleListFilter):
    title = "Ombor holati"
    parameter_name = "stock_level"

    def lookups(self, request, model_admin):
        return (
            ("low", "Kam qolgan (5 yoki kam)"),
            ("empty", "Tugagan"),
        )

    def queryset(self, request, queryset):
        if self.value() == "low":
            return queryset.filter(stock__gt=0, stock__lte=LOW_STOCK_THRESHOLD)
        if self.value() == "empty":
            return queryset.filter(stock=0)
        return queryset


@admin.register(Product, site=admin_site)
class ProductAdmin(admin.ModelAdmin):
    readonly_fields = ("image_preview",)
    list_display = (
        "image_thumbnail",
        "name",
        "category",
        "price",
        "discount_price",
        "stock",
        "stock_warning",
        "is_active",
    )
    list_filter = ("category", "is_active", LowStockFilter)
    search_fields = ("name", "description", "use_cases")
    list_select_related = ("category",)
    list_per_page = 25
    ordering = ("name",)
    fieldsets = (
        ("Asosiy ma’lumotlar", {
            "fields": ("name", "category", "description"),
            "description": "Saytda ko‘rinadigan mahsulot nomi, kategoriyasi va qisqa tavsifini kiriting.",
        }),
        ("Mahsulot rasmi", {
            "fields": ("uploaded_image", "image_url", "image_preview"),
            "description": "Rasmni kompyuterdan tanlang. Istasangiz, uning o‘rniga internetdagi rasm manzilini ham kiriting.",
        }),
        ("Narx va ombor", {
            "fields": ("price", "discount_price", "stock"),
            "description": "Narx va chegirma narxini so‘mda kiriting. Chegirmasiz bo‘lsa, chegirma maydonini bo‘sh qoldiring.",
        }),
        ("Saytda ko‘rsatish", {
            "fields": ("is_active",),
            "description": "Belgi yoqilgan bo‘lsa, mahsulot mijozlarga ko‘rinadi.",
        }),
        ("Tavsiya yordamchisi uchun (ixtiyoriy)", {
            "fields": ("use_cases", "quality_tier"),
            "description": "Yordamchi mijozga mos mahsulot tavsiya qilishi uchun foydalanish holatlarini vergul bilan yozing.",
            "classes": ("collapse",),
        }),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "image_url":
            kwargs["label"] = "Yoki rasm havolasi"
            kwargs["help_text"] = (
                "Kompyuterdan rasm yuklasangiz, bu maydonni bo‘sh qoldiring."
            )
        if db_field.name == "stock":
            kwargs["help_text"] = (
                "Ombordagi jami dona soni. Har bir o‘zgarish ombor jurnaliga yoziladi."
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def has_change_permission(self, request, obj=None):
        return (
            super().has_change_permission(request, obj)
            or request.user.has_perm("root.change_product_stock")
        )

    def get_readonly_fields(self, request, obj=None):
        if (
            request.user.has_perm("root.change_product_stock")
            and not request.user.has_perm("root.change_product")
        ):
            return tuple(
                field.name
                for field in self.model._meta.fields
                if field.name != "stock"
            ) + ("image_preview",)
        return super().get_readonly_fields(request, obj)

    def save_model(self, request, obj, form, change):
        obj._stock_changed_by = request.user
        if change and "stock" in form.changed_data:
            obj._stock_change_note = "Admin paneldan ombor qoldig‘i yangilandi"
        super().save_model(request, obj, form, change)

    @admin.display(description="Rasm ko‘rinishi")
    def image_preview(self, obj):
        image_url = obj.display_image_url if obj else ""
        if not image_url:
            return "Rasm qo‘yilmagan"
        return format_html(
            '<img src="{}" alt="{}" style="max-width:180px;max-height:180px;object-fit:contain;">',
            image_url,
            obj.name,
        )

    @admin.display(description="Rasm")
    def image_thumbnail(self, obj):
        image_url = obj.display_image_url
        if not image_url:
            return format_html(
                '<span style="display:inline-grid;width:48px;height:48px;place-items:center;'
                'border-radius:8px;background:#f5d7b5;color:#8f431c;font-weight:800;">{}</span>',
                obj.name[:1].upper(),
            )
        return format_html(
            '<img src="{}" alt="{}" style="width:48px;height:48px;object-fit:cover;'
            'border-radius:8px;border:1px solid #e1cfbb;">',
            image_url,
            obj.name,
        )

    @admin.display(description="Ombor ogohlantirishi")
    def stock_warning(self, obj):
        if obj.stock == 0:
            return format_html(
                '<strong style="color:#ba2121;">{}</strong>',
                "Tugagan",
            )
        if obj.stock <= LOW_STOCK_THRESHOLD:
            return format_html(
                '<strong style="color:#a66b00;">{}</strong>',
                "Kam qoldi",
            )
        return "Yetarli"


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    can_delete = False
    verbose_name = "Buyurtmadagi mahsulot"
    verbose_name_plural = "Buyurtmadagi mahsulotlar"

    def get_fields(self, request, obj=None):
        if obj is None:
            return ("product", "quantity")
        return ("product", "product_name", "unit_price", "quantity")

    def get_readonly_fields(self, request, obj=None):
        if obj is None:
            return ()
        return ("product", "product_name", "unit_price", "quantity")

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "product":
            kwargs["queryset"] = Product.objects.with_current_price().filter(
                is_active=True,
                stock__gt=0,
            ).select_related("category")
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        if obj is None:
            original_clean = formset.form.clean

            def clean(form):
                cleaned_data = original_clean(form)
                product = cleaned_data.get("product")
                quantity = cleaned_data.get("quantity")
                if product and quantity:
                    if quantity > product.stock:
                        raise ValidationError(
                            f"{product.name} omborida faqat {product.stock} dona bor."
                        )
                return cleaned_data

            formset.form.clean = clean
        return formset


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    can_delete = False
    fields = ("status", "changed_at", "changed_by", "note")
    readonly_fields = fields
    verbose_name = "Holat o‘zgarishi"
    verbose_name_plural = "Buyurtma holatlari tarixi"


@admin.register(Order, site=admin_site)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer_name",
        "phone",
        "order_total",
        "status",
        "payment_method",
        "payment_status",
        "map_link",
        "created_at",
    )
    list_filter = ("status", "payment_method", "payment_status", "created_at")
    search_fields = ("customer_name", "phone", "address")
    list_select_related = ("user",)
    list_per_page = 25
    date_hierarchy = "created_at"
    readonly_fields = ("map_link", "created_at", "order_total")
    inlines = (OrderItemInline, OrderStatusHistoryInline)
    actions = (
        "export_selected_orders_csv",
        "mark_selected_as_processing",
        "mark_selected_as_sent",
        "mark_selected_as_completed",
        "mark_selected_as_cancelled",
    )
    fieldsets = (
        ("Mijoz va yetkazib berish", {
            "fields": (
                "customer_name",
                "phone",
                "address",
                "branch",
                ("latitude", "longitude"),
                "map_link",
                "user",
            ),
        }),
        ("Buyurtma holati", {
            "fields": ("status", "order_total"),
            "description": "Holatni o‘zgartirsangiz, mijoz buyurtmasining qayerdaligini bilib turadi.",
        }),
        ("To‘lov", {
            "fields": ("payment_method", "payment_status"),
            "description": "Click/Payme to‘lovi mijozga havola yuborilgach, haqiqatan to‘langanidan so‘ng “To‘langan” deb belgilang.",
        }),
        ("Vaqt", {"fields": ("created_at",), "classes": ("collapse",)}),
    )

    def get_readonly_fields(self, request, obj=None):
        if obj is None:
            return ("map_link", "created_at", "order_total")
        return (
            "customer_name",
            "phone",
            "address",
            "latitude",
            "longitude",
            "map_link",
            "user",
            "created_at",
            "order_total",
        )

    def save_formset(self, request, form, formset, change):
        if change:
            super().save_formset(request, form, formset, change)
            return

        with transaction.atomic():
            for inline_form in formset.forms:
                if not inline_form.cleaned_data or inline_form.cleaned_data.get("DELETE"):
                    continue
                product = inline_form.cleaned_data["product"]
                quantity = inline_form.cleaned_data["quantity"]
                if quantity > product.stock:
                    raise ValidationError(
                        f"{product.name} omborida faqat {product.stock} dona bor."
                    )
                inline_form.instance.product = product
                inline_form.instance.product_name = product.name
                inline_form.instance.unit_price = product.current_price
                inline_form.instance.quantity = quantity
                product.stock -= quantity
                product._stock_changed_by = request.user
                product._stock_change_note = (
                    f"Admin buyurtma #{form.instance.pk} uchun chiqim"
                    if form.instance.pk
                    else "Admin buyurtma uchun chiqim"
                )
                product.save(update_fields=["stock"])
            super().save_formset(request, form, formset, change)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "status":
            kwargs["help_text"] = (
                "Yangi — qabul qilindi; Tayyorlanmoqda — tayyorlayapmiz; "
                "Yo‘lda — kuryerga topshirildi; Yetkazildi — mijoz oldi."
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _order_total=Sum(F("items__unit_price") * F("items__quantity"))
        )

    def save_model(self, request, obj, form, change):
        obj._status_changed_by = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description="Jami (so‘m)", ordering="_order_total")
    def order_total(self, obj):
        return f"{obj._order_total or 0:,.0f}"

    @admin.display(description="Xaritadagi manzil")
    def map_link(self, obj):
        if obj.latitude is None or obj.longitude is None:
            return "Mijoz xaritadan nuqta tanlamagan"
        return format_html(
            '<a href="https://www.openstreetmap.org/?mlat={}&mlon={}#map=16/{}/{}" target="_blank" rel="noopener noreferrer">Xaritada ochish</a>',
            obj.latitude,
            obj.longitude,
            obj.latitude,
            obj.longitude,
        )

    @staticmethod
    def _set_status(queryset, request, status):
        changed_count = 0
        for order in queryset.iterator():
            if order.status == status:
                continue
            order.status = status
            order._status_changed_by = request.user
            order.save(update_fields=("status",))
            changed_count += 1
        return changed_count

    @admin.action(description="Tanlanganlarni: Tayyorlanmoqda")
    def mark_selected_as_processing(self, request, queryset):
        count = self._set_status(queryset, request, Order.Status.PROCESSING)
        self.message_user(request, f"{count} ta buyurtma tayyorlanmoqda holatiga o‘tkazildi.")

    @admin.action(description="Tanlanganlarni: Yo‘lda")
    def mark_selected_as_sent(self, request, queryset):
        count = self._set_status(queryset, request, Order.Status.SENT)
        self.message_user(request, f"{count} ta buyurtma yo‘lda holatiga o‘tkazildi.")

    @admin.action(description="Tanlanganlarni: Yetkazildi")
    def mark_selected_as_completed(self, request, queryset):
        count = self._set_status(queryset, request, Order.Status.COMPLETED)
        self.message_user(request, f"{count} ta buyurtma yetkazildi deb belgilandi.")

    @admin.action(description="Tanlanganlarni: Bekor qilindi")
    def mark_selected_as_cancelled(self, request, queryset):
        count = self._set_status(queryset, request, Order.Status.CANCELLED)
        self.message_user(request, f"{count} ta buyurtma bekor qilindi.")

    @staticmethod
    def _safe_csv_text(value):
        value = str(value or "")
        if value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
            return "'" + value
        return value

    @admin.action(description="Tanlangan buyurtmalarni Excel uchun CSV faylga yuklash")
    def export_selected_orders_csv(self, request, queryset):
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Buyurtma raqami",
            "Sana",
            "Mijoz",
            "Telefon",
            "Manzil",
            "Kenglik",
            "Uzunlik",
            "Holati",
            "To‘lov usuli",
            "To‘lov holati",
            "Mahsulotlar",
            "Jami (so‘m)",
        ])
        for order in queryset.prefetch_related("items").iterator(chunk_size=200):
            products = "; ".join(
                f"{item.product_name} x {item.quantity}" for item in order.items.all()
            )
            total = sum(
                (item.unit_price * item.quantity for item in order.items.all()),
                start=Decimal("0"),
            )
            writer.writerow([
                order.pk,
                timezone.localtime(order.created_at).strftime("%Y-%m-%d %H:%M"),
                self._safe_csv_text(order.customer_name),
                self._safe_csv_text(order.phone),
                self._safe_csv_text(order.address),
                order.latitude or "",
                order.longitude or "",
                self._safe_csv_text(order.get_status_display()),
                self._safe_csv_text(order.get_payment_method_display()),
                self._safe_csv_text(order.get_payment_status_display()),
                self._safe_csv_text(products),
                f"{total:.2f}",
            ])

        response = HttpResponse(
            "\ufeff" + output.getvalue(),
            content_type="text/csv; charset=utf-8",
        )
        response["Content-Disposition"] = (
            f'attachment; filename="jmmarket-orders-{timezone.localdate():%Y-%m-%d}.csv"'
        )
        return response


@admin.register(StockHistory, site=admin_site)
class StockHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "product_thumbnail",
        "product_name",
        "movement",
        "previous_stock",
        "new_stock",
        "difference",
        "note",
        "changed_by",
        "changed_at",
    )
    list_filter = ("changed_at", "changed_by")
    search_fields = ("product_name", "note", "changed_by__username")
    readonly_fields = tuple(field.name for field in StockHistory._meta.fields) + ("difference",)
    date_hierarchy = "changed_at"
    list_select_related = ("product", "changed_by")
    list_per_page = 50

    @admin.display(description="O‘zgarish")
    def difference(self, obj):
        if obj.previous_stock is None:
            return f"+{obj.new_stock}"
        return f"{obj.difference:+d}"

    @admin.display(description="Rasm")
    def product_thumbnail(self, obj):
        if obj.product and obj.product.display_image_url:
            return format_html(
                '<img src="{}" alt="{}" style="width:44px;height:44px;object-fit:cover;'
                'border-radius:8px;border:1px solid #e1cfbb;">',
                obj.product.display_image_url,
                obj.product_name,
            )
        return format_html(
            '<span style="display:inline-grid;width:44px;height:44px;place-items:center;'
            'border-radius:8px;background:#f5d7b5;color:#8f431c;font-weight:800;">{}</span>',
            obj.product_name[:1].upper(),
        )

    @admin.display(description="Kirim / chiqim")
    def movement(self, obj):
        difference = obj.difference
        if difference > 0:
            return format_html(
                '<strong style="color:#2f7d32;">+{} KIRIM</strong>',
                difference,
            )
        if difference < 0:
            return format_html(
                '<strong style="color:#c62f25;">{} CHIQIM</strong>',
                difference,
            )
        return "O‘zgarmagan"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(ProductReview, site=admin_site)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ("product_name", "rating", "usage_note", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("order_item__product_name", "usage_note")
    readonly_fields = ("order_item", "rating", "usage_note", "created_at")
    list_select_related = ("order_item",)

    @admin.display(description="Mahsulot")
    def product_name(self, obj):
        return obj.order_item.product_name


@admin.register(ProductComment, site=admin_site)
class ProductCommentAdmin(admin.ModelAdmin):
    list_display = ("product", "name", "rating", "comment", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("product__name", "name", "comment")
    readonly_fields = ("product", "name", "rating", "comment", "created_at")
    list_select_related = ("product",)
    list_per_page = 50


@admin.register(SupportMessage, site=admin_site)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "user", "status", "created_at", "answered_at")
    list_filter = ("status", "created_at")
    search_fields = ("subject", "message", "admin_reply", "user__username", "user__email")
    list_select_related = ("user",)
    readonly_fields = ("user", "subject", "message", "created_at")
    fields = ("user", "subject", "message", "status", "admin_reply", "created_at", "answered_at")
    list_per_page = 30

    def save_model(self, request, obj, form, change):
        if obj.admin_reply.strip() and obj.status != SupportMessage.Status.ANSWERED:
            obj.status = SupportMessage.Status.ANSWERED
        if obj.status == SupportMessage.Status.ANSWERED and obj.answered_at is None:
            obj.answered_at = timezone.now()
        super().save_model(request, obj, form, change)
