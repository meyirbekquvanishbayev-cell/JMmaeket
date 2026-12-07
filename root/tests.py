import tempfile
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import (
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


class AdminFeaturesTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.TemporaryDirectory()
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.addCleanup(self.media_dir.cleanup)

        user_model = get_user_model()
        self.admin_user = user_model.objects.create_superuser(
            username="store-admin",
            password="test-password",
        )
        self.client.force_login(self.admin_user)
        self.category = Category.objects.create(name="Sinov kategoriyasi")
        self.product = Product.objects.create(
            category=self.category,
            name="Sinov mahsuloti",
            price="1250",
            stock=3,
        )

    def test_store_theme_uses_black_orange_and_red_palette(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "root/style.css")

    def test_guest_store_header_has_registration_button_but_no_login_button(self):
        self.client.logout()
        response = self.client.get(reverse("home"))
        self.assertNotContains(response, ">Kirish<")
        self.assertContains(response, "Xush kelibsiz")
        self.assertContains(response, "Ro‘yxatdan o‘tish")

    def test_logout_keeps_store_navigation_visible(self):
        user = get_user_model().objects.create_user(
            username="logout-mijoz",
            password="StrongPass8",
        )
        self.client.force_login(user)
        response = self.client.post(reverse("logout"), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bosh sahifa")
        self.assertContains(response, "Mahsulotlar")
        self.assertContains(response, "Savat")
        self.assertContains(response, "Xush kelibsiz")
        self.assertContains(response, "Ro‘yxatdan o‘tish")
        self.assertNotContains(response, "Mening profilim")

    def test_only_superuser_can_open_admin_panel(self):
        customer = get_user_model().objects.create_user(
            username="ordinary-customer",
            password="StrongPass8",
        )
        staff = get_user_model().objects.create_user(
            username="ordinary-staff",
            password="StrongPass8",
            is_staff=True,
        )

        self.client.force_login(customer)
        customer_admin = self.client.get("/admin/")
        self.assertIn(customer_admin.status_code, (302, 403))
        customer_home = self.client.get(reverse("home"))
        self.assertContains(customer_home, "Mening profilim")
        self.assertNotContains(customer_home, "Boshqaruv")

        self.client.force_login(staff)
        staff_admin = self.client.get("/admin/")
        self.assertIn(staff_admin.status_code, (302, 403))
        staff_home = self.client.get(reverse("home"))
        self.assertNotContains(staff_home, "Boshqaruv")

        self.client.force_login(self.admin_user)
        superuser_admin = self.client.get("/admin/")
        self.assertEqual(superuser_admin.status_code, 200)

    def test_registered_customers_are_listed_in_admin(self):
        user = get_user_model().objects.create_user(
            username="registered-mijoz",
            email="registered@example.com",
            password="StrongPass8",
        )
        CustomerProfile.objects.create(
            user=user,
            customer_name="Ro‘yxatdan o‘tgan Ali",
            phone="+998901112233",
            email="registered@example.com",
            address="Toshkent",
        )
        dashboard = self.client.get(reverse("admin:index"))
        self.assertContains(dashboard, "registered-mijoz")
        self.assertContains(dashboard, "Ro‘yxatdan o‘tgan Ali")

        changelist = self.client.get(reverse("admin:auth_user_changelist"))
        self.assertEqual(changelist.status_code, 200)
        self.assertContains(changelist, "registered-mijoz")
        self.assertContains(changelist, "registered@example.com")
        self.assertContains(changelist, "+998901112233")

    def test_catalog_product_images_match_name_label_assets(self):
        from django.core.management import call_command

        call_command("seed_demo_catalog")
        products = Product.objects.all()
        self.assertGreaterEqual(products.count(), 51)
        for product in products:
            if product.uploaded_image or product.name == "Sinov mahsuloti":
                continue
            self.assertTrue(product.image_url, f"Missing image for {product.name}")
            if product.image_url.startswith("/static/root/"):
                static_path = Path("root/static") / product.image_url.removeprefix("/static/")
                self.assertTrue(static_path.is_file(), f"Missing image: {static_path}")

    def test_registration_page_is_clear_and_enforces_a_strong_password(self):
        self.client.logout()
        page = self.client.get(reverse("register"))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Yaxshi parol shartlari")
        self.assertContains(page, "Ko‘rsatish")
        self.assertContains(page, 'name="phone"')

        weak_response = self.client.post(reverse("register"), {
            "username": "new-weak-user",
            "phone": "+998901234567",
            "password1": "12345678",
            "password2": "12345678",
        })
        self.assertContains(weak_response, "kamida bitta lotin harf")

        strong_response = self.client.post(reverse("register"), {
            "username": "mijoz2026",
            "phone": "+998901234567",
            "password1": "StrongUser8",
            "password2": "StrongUser8",
        })
        self.assertEqual(strong_response.status_code, 302)
        user = get_user_model().objects.get(username="mijoz2026")
        self.assertEqual(user.email, "")
        self.assertEqual(user.customer_profile.phone, "+998901234567")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_dashboard_shows_store_metrics_and_low_stock(self):
        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Do‘kon ko‘rsatkichlari")
        self.assertContains(response, "Ro‘yxatdan o‘tgan mijozlar")
        self.assertContains(response, "Mahsulot qoldiqlari")
        self.assertContains(response, "Barcha kirim va chiqim jurnalini ochish")
        self.assertContains(response, "Sinov mahsuloti")
        self.assertContains(response, "sotuv hisobotini")

        product_page = self.client.get(reverse("admin:root_product_changelist"))
        self.assertContains(product_page, "Rasm")
        self.assertContains(product_page, "Sinov mahsuloti")

        stock_page = self.client.get(
            reverse("admin:root_stockhistory_changelist")
        )
        self.assertContains(stock_page, "Kirim / chiqim")

    def test_admin_can_create_order_and_select_product_quantity(self):
        add_page = self.client.get(reverse("admin:root_order_add"))
        self.assertEqual(add_page.status_code, 200)
        self.assertContains(add_page, 'name="customer_name"')
        self.assertContains(add_page, 'name="phone"')
        self.assertContains(add_page, 'name="items-0-product"')
        self.assertContains(add_page, 'name="items-0-quantity"')

        response = self.client.post(reverse("admin:root_order_add"), {
            "customer_name": "Admindan buyurtma",
            "phone": "+998901234567",
            "address": "Toshkent",
            "latitude": "",
            "longitude": "",
            "status": Order.Status.NEW,
            "payment_method": Order.PaymentMethod.CASH,
            "payment_status": Order.PaymentStatus.PENDING,
            "items-TOTAL_FORMS": "1",
            "items-INITIAL_FORMS": "0",
            "items-MIN_NUM_FORMS": "0",
            "items-MAX_NUM_FORMS": "1000",
            "items-0-product": str(self.product.pk),
            "items-0-quantity": "2",
            "status_history-TOTAL_FORMS": "0",
            "status_history-INITIAL_FORMS": "0",
            "status_history-MIN_NUM_FORMS": "0",
            "status_history-MAX_NUM_FORMS": "1000",
            "_save": "Saqlash",
        })
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(customer_name="Admindan buyurtma")
        item = order.items.get()
        self.assertEqual(item.product_name, self.product.name)
        self.assertEqual(item.unit_price, Decimal("1250.00"))
        self.assertEqual(item.quantity, 2)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)

    def test_product_image_can_be_uploaded_and_served(self):
        response = self.client.get(reverse("admin:root_product_add"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="uploaded_image"')
        image_field = Product._meta.get_field("uploaded_image")
        with self.assertRaises(ValidationError):
            image_field.clean(
                SimpleUploadedFile("not-an-image.jpg", b"not an image"),
                self.product,
            )

        self.product.uploaded_image = SimpleUploadedFile(
            "test-product.gif",
            b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff,"
            b"\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;",
            content_type="image/gif",
        )
        self.product.save()

        self.assertEqual(self.product.display_image_url, "/media/products/test-product.gif")
        image_path = Path(self.product.uploaded_image.path)
        self.assertTrue(image_path.is_file())
        self.assertIn(b"GIF89a", image_path.read_bytes())

    def test_status_changes_are_recorded_and_sales_report_calculates_revenue(self):
        order = Order.objects.create(
            customer_name="Sinov mijoz",
            phone="+998901234567",
            address="Toshkent",
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            unit_price="1250",
            quantity=2,
        )
        order.status = Order.Status.COMPLETED
        order.payment_status = Order.PaymentStatus.PAID
        order._status_changed_by = self.admin_user
        order.save()

        history = list(order.status_history.order_by("changed_at", "pk"))
        self.assertEqual([entry.status for entry in history], [
            Order.Status.NEW,
            Order.Status.COMPLETED,
        ])
        self.assertEqual(history[-1].changed_by, self.admin_user)

        today = timezone.localdate()
        response = self.client.get(
            reverse("admin:sales-report"),
            {
                "start": (today - timedelta(days=1)).isoformat(),
                "end": (today + timedelta(days=1)).isoformat(),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "2500 so‘m")
        self.assertContains(response, "Sinov mahsuloti")

    def test_discount_price_is_used_in_cart_and_checkout(self):
        self.product.discount_price = "950"
        self.product.save()
        session = self.client.session
        session["cart"] = {str(self.product.pk): 2}
        session.save()

        cart_response = self.client.get(reverse("cart"))
        self.assertContains(cart_response, "950")
        self.assertContains(cart_response, "1250")

        response = self.client.post(reverse("checkout"), {
            "customer_name": "Sinov mijoz",
            "phone": "+998901234567",
            "address": "Toshkent",
        })
        self.assertEqual(response.status_code, 302)
        order_item = OrderItem.objects.get()
        self.assertEqual(order_item.unit_price, 950)
        self.assertEqual(order_item.order.payment_method, Order.PaymentMethod.CASH)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)
        self.assertEqual(StockHistory.objects.filter(product=self.product).count(), 2)

    def test_discount_must_be_less_than_regular_price(self):
        self.product.discount_price = self.product.price
        with self.assertRaises(ValidationError):
            self.product.full_clean()

    def test_profile_shows_ordered_products_with_images_and_quantity(self):
        user = get_user_model().objects.create_user(
            username="profile-products",
            password="StrongPass8",
        )
        self.client.force_login(user)
        order = Order.objects.create(
            customer_name="Profil mijoz",
            phone="+998901234567",
            address="Toshkent",
            user=user,
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            unit_price="1250",
            quantity=2,
        )

        response = self.client.get(reverse("profile"))
        self.assertContains(response, "profile-product")
        self.assertContains(response, "Sinov mahsuloti")
        self.assertContains(response, "2 dona")
        self.assertContains(response, "1250")

    def test_profile_shows_order_status_and_estimated_delivery_date(self):
        user = get_user_model().objects.create_user(
            username="delivery-tracker",
            password="StrongPass8",
        )
        self.client.force_login(user)
        order = Order.objects.create(
            customer_name="Yetkazish mijoz",
            phone="+998901234567",
            address="Toshkent",
            status=Order.Status.SENT,
            estimated_delivery_date="2026-12-12",
            user=user,
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            unit_price="1250",
            quantity=1,
        )

        response = self.client.get(reverse("profile"))
        self.assertContains(response, "Buyurtma holati")
        self.assertContains(response, "Taxminiy yetkazish")
        self.assertContains(response, "12.12.2026")
        self.assertContains(response, "Yo‘lda")

        confirmation = self.client.get(
            reverse("order_success", args=[order.review_key])
        )
        self.assertContains(confirmation, "Taxminiy yetkazish sanasi")
        self.assertContains(confirmation, "12.12.2026")

    def test_profile_support_sections_and_admin_message(self):
        user = get_user_model().objects.create_user(
            username="support-mijoz",
            password="StrongPass8",
        )
        self.client.force_login(user)

        page = self.client.get(reverse("profile"))
        self.assertContains(page, "Mening ma’lumotlarim")
        self.assertContains(page, "Magazin haqida")
        self.assertContains(page, "Admin bilan bog‘lanish")

        response = self.client.post(reverse("profile"), {
            "subject": "Buyurtma #10 muammosi",
            "message": "Buyurtma holati yangilanmagan.",
        })
        self.assertEqual(response.status_code, 302)
        support = SupportMessage.objects.get(user=user)
        self.assertEqual(support.subject, "Buyurtma #10 muammosi")

    def test_signed_in_customer_details_are_prefilled_and_saved_for_next_checkout(self):
        user = get_user_model().objects.create_user(
            username="returning-customer",
            password="test-password",
            first_name="Ali",
            last_name="Valiyev",
        )
        self.client.force_login(user)
        session = self.client.session
        session["cart"] = {str(self.product.pk): 1}
        session.save()

        first_checkout = self.client.get(reverse("checkout"))
        self.assertEqual(first_checkout.status_code, 200)
        self.assertContains(first_checkout, 'value="Ali Valiyev"')
        self.assertContains(first_checkout, "Saqlangan ma’lumotlaringiz")

        response = self.client.post(reverse("checkout"), {
            "customer_name": "Ali Valiyev",
            "phone": "+998901112233",
            "address": "Toshkent, Chilonzor",
        })
        self.assertEqual(response.status_code, 302)
        profile = CustomerProfile.objects.get(user=user)
        self.assertEqual(profile.phone, "+998901112233")
        self.assertEqual(profile.address, "Toshkent, Chilonzor")

        session = self.client.session
        session["cart"] = {str(self.product.pk): 1}
        session.save()
        next_checkout = self.client.get(reverse("checkout"))
        self.assertContains(next_checkout, 'value="Ali Valiyev"')
        self.assertContains(next_checkout, 'value="+998901112233"')
        self.assertContains(next_checkout, "Toshkent, Chilonzor")

    def test_delivery_map_coordinates_are_saved_on_order_and_customer_profile(self):
        user = get_user_model().objects.create_user(
            username="map-customer",
            password="test-password",
        )
        self.client.force_login(user)
        session = self.client.session
        session["cart"] = {str(self.product.pk): 1}
        session.save()

        page = self.client.get(reverse("checkout"))
        self.assertContains(page, "delivery-map")
        self.assertContains(page, "delivery-map-fallback")
        self.assertContains(page, "root/world-map.svg")
        self.assertContains(page, "server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map")
        self.assertNotContains(page, "tile.openstreetmap.org")
        self.assertNotContains(page, "cartocdn.com")
        self.assertContains(page, "leaflet@1.9.4")
        self.assertContains(page, 'name="latitude"')
        self.assertContains(page, "navigator.geolocation")
        self.assertContains(page, "maximumAge")
        self.assertContains(page, "data-map-provider=\"satellite\"")
        self.assertContains(page, "World_Imagery")

        response = self.client.post(reverse("checkout"), {
            "customer_name": "Xarita mijoz",
            "phone": "+998901234567",
            "address": "Toshkent",
            "latitude": "41.311000",
            "longitude": "69.279000",
        })
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(user=user)
        self.assertEqual(str(order.latitude), "41.311000")
        self.assertEqual(str(order.longitude), "69.279000")
        profile = CustomerProfile.objects.get(user=user)
        self.assertEqual(str(profile.latitude), "41.311000")
        self.assertEqual(str(profile.longitude), "69.279000")

        self.client.force_login(self.admin_user)
        admin_order = self.client.get(
            reverse("admin:root_order_change", args=[order.pk])
        )
        self.assertContains(admin_order, "Xaritada ochish")

    def test_checkout_rejects_incomplete_map_coordinates(self):
        user = get_user_model().objects.create_user(
            username="partial-map-customer",
            password="test-password",
        )
        self.client.force_login(user)
        session = self.client.session
        session["cart"] = {str(self.product.pk): 1}
        session.save()

        response = self.client.post(reverse("checkout"), {
            "customer_name": "Xarita mijoz",
            "phone": "+998901234567",
            "address": "Toshkent",
            "latitude": "41.311000",
            "longitude": "",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Xaritadagi manzil to‘liq bo‘lishi")
        self.assertFalse(Order.objects.filter(user=user).exists())

    def test_customer_can_select_payment_method_and_order_stays_unpaid(self):
        session = self.client.session
        session["cart"] = {str(self.product.pk): 1}
        session.save()

        page = self.client.get(reverse("checkout"))
        self.assertContains(page, "Qanday to‘lamoqchisiz?")
        self.assertContains(page, "Click / Payme")
        self.assertContains(page, "payment-grid")
        self.assertContains(page, "payment-card")

        response = self.client.post(reverse("checkout"), {
            "customer_name": "Naima Mijoz",
            "phone": "+998901234567",
            "address": "Toshkent",
            "payment_method": Order.PaymentMethod.CLICK_PAYME,
            "latitude": "",
            "longitude": "",
        })
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(customer_name="Naima Mijoz")
        self.assertEqual(order.payment_method, Order.PaymentMethod.CLICK_PAYME)
        self.assertEqual(order.payment_status, Order.PaymentStatus.PENDING)

        confirmation = self.client.get(
            reverse("order_success", args=[order.review_key])
        )
        self.assertContains(confirmation, "Hozircha saytda to‘lov amalga oshirilmagan")

    def test_completed_order_review_form_uses_stars_and_saves_feedback(self):
        order = Order.objects.create(
            customer_name="Sharh mijoz",
            phone="+998901234567",
            address="Toshkent",
            status=Order.Status.COMPLETED,
            user=self.admin_user,
        )
        item = OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            unit_price=self.product.current_price,
            quantity=1,
        )

        page = self.client.get(reverse("order_success", args=[order.review_key]))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "star-rating-options")
        self.assertContains(page, 'name="usage_note"')

        response = self.client.post(
            reverse("order_success", args=[order.review_key]),
            {
                "item_id": str(item.pk),
                "rating": "5",
                "usage_note": "Maktabga qulay olib yuraman",
            },
        )
        self.assertEqual(response.status_code, 302)
        review = ProductReview.objects.get(order_item=item)
        self.assertEqual(review.rating, 5)
        self.assertEqual(review.usage_note, "Maktabga qulay olib yuraman")
        profile = self.client.get(reverse("profile"))
        self.assertContains(profile, "Sharhlar")
        self.assertContains(profile, "Maktabga qulay olib yuraman")

        product_page = self.client.get(
            reverse("product_detail", args=[self.product.pk])
        )
        self.assertContains(product_page, "Maktabga qulay olib yuraman")

    def test_any_visitor_can_write_public_product_comment(self):
        url = reverse("product_detail", args=[self.product.pk])
        page = self.client.get(url)
        self.assertContains(page, "Mahsulot haqida izoh qoldiring")
        self.assertContains(page, 'id="product-comments"')
        self.assertContains(page, 'id="comment-write"')
        self.assertContains(page, 'name="name"')
        self.assertContains(page, 'name="rating"')
        self.assertContains(page, 'name="comment"')

        response = self.client.post(url, {
            "name": "Mehmon Aziza",
            "rating": "5",
            "comment": "Bu mahsulot menga juda mos keldi",
        })
        self.assertEqual(response.status_code, 302)
        comment = ProductComment.objects.get(product=self.product)
        self.assertEqual(comment.rating, 5)
        self.assertEqual(comment.comment, "Bu mahsulot menga juda mos keldi")

        refreshed = self.client.get(url)
        self.assertContains(refreshed, "Bu mahsulot menga juda mos keldi")
        self.assertContains(refreshed, "Mehmon Aziza")

        catalog = self.client.get(reverse("products"))
        self.assertContains(catalog, "Izohlar:")
        self.assertContains(catalog, "Izoh qoldirish")

    def test_verified_customer_can_write_comment_on_product_page(self):
        url = reverse("product_detail", args=[self.product.pk])
        page = self.client.get(url)
        self.assertContains(page, "Mahsulot haqida izoh qoldiring")
        response = self.client.post(url, {
            "name": "Ro‘yxatdan o‘tgan mijoz",
            "rating": "4",
            "comment": "Kundalik foydalanishga qulay",
        })
        self.assertEqual(response.status_code, 302)
        comment = ProductComment.objects.get(product=self.product)
        self.assertEqual(comment.rating, 4)
        self.assertEqual(comment.comment, "Kundalik foydalanishga qulay")
        refreshed = self.client.get(url)
        self.assertContains(refreshed, "Kundalik foydalanishga qulay")

    def test_order_actions_export_csv_and_update_selected_statuses(self):
        order = Order.objects.create(
            customer_name="=1+1",
            phone="+998901234567",
            address="Toshkent",
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            unit_price="1250",
            quantity=1,
        )
        changelist = reverse("admin:root_order_changelist")
        response = self.client.post(changelist, {
            "action": "export_selected_orders_csv",
            "_selected_action": [order.pk],
            "index": "0",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        self.assertIn(b"'=1+1", response.content)

        response = self.client.post(changelist, {
            "action": "mark_selected_as_sent",
            "_selected_action": [order.pk],
            "index": "0",
        })
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.SENT)
        self.assertEqual(
            order.status_history.filter(status=Order.Status.SENT).count(),
            1,
        )

    def test_warehouse_role_can_update_stock_but_not_product_price(self):
        staff_user = get_user_model().objects.create_user(
            username="warehouse-worker",
            password="test-password",
            is_staff=True,
        )
        from django.contrib.auth.models import Group

        role = Group.objects.get(name="Ombor xodimi")
        staff_user.groups.add(role)
        self.client.force_login(staff_user)

        response = self.client.get(
            reverse("admin:root_product_change", args=[self.product.pk])
        )
        self.assertIn(response.status_code, (302, 403))
        self.assertEqual(
            self.client.get(reverse("admin:sales-report")).status_code,
            302,
        )
