import re
from decimal import Decimal

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.validators import MinValueValidator

from .models import (
    Branch,
    Category,
    Order,
    Product,
    ProductComment,
    ProductReview,
    SupportMessage,
)


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            "placeholder": "Masalan: name@gmail.com",
            "autocomplete": "email",
        }),
    )
    phone = forms.CharField(
        max_length=30,
        label="Telefon raqami",
        widget=forms.TextInput(attrs={
            "placeholder": "+998 90 123 45 67",
            "autocomplete": "tel",
        }),
    )

    class Meta:
        model = get_user_model()
        fields = ("username", "email")
        labels = {
            "username": "Foydalanuvchi nomi",
            "email": "Email",
        }
        widgets = {
            "username": forms.TextInput(attrs={
                "placeholder": "Masalan: jm_user",
                "autocomplete": "username",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Parol"
        self.fields["password1"].widget.attrs.update({
            "autocomplete": "new-password",
            "placeholder": "Kamida 8 ta belgi",
        })
        self.fields["password2"].label = "Parolni takrorlang"
        self.fields["password2"].widget.attrs.update({
            "autocomplete": "new-password",
            "placeholder": "Parolni yana kiriting",
        })
        self.fields["password1"].help_text = ""
        self.fields["password2"].help_text = ""

    def clean_password1(self):
        password = self.cleaned_data.get("password1", "")
        if len(password) < 8:
            raise forms.ValidationError("Parol kamida 8 ta belgidan iborat bo‘lishi kerak.")
        if not re.search(r"[A-Za-z]", password):
            raise forms.ValidationError("Parolda kamida bitta lotin harf bo‘lishi kerak.")
        if not re.search(r"\d", password):
            raise forms.ValidationError("Parolda kamida bitta raqam bo‘lishi kerak.")
        return password

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not re.fullmatch(r"[+()\d\s-]{7,30}", phone):
            raise forms.ValidationError("Telefon raqamini to‘g‘ri kiriting.")
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"].strip()
        if commit:
            user.save()
        return user


class ProductCommentForm(forms.ModelForm):
    class Meta:
        model = ProductComment
        fields = ["name", "rating", "comment"]
        labels = {
            "name": "Ismingiz (ixtiyoriy)",
            "rating": "Mahsulotga baho",
            "comment": "Izohingiz",
        }
        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Masalan: Aziz",
                "autocomplete": "name",
            }),
            "rating": forms.RadioSelect(attrs={"class": "star-rating-input"}),
            "comment": forms.Textarea(attrs={
                "placeholder": "Mahsulot haqida qisqa izoh yozing",
                "maxlength": "500",
                "rows": "4",
            }),
        }


class SupportMessageForm(forms.ModelForm):
    class Meta:
        model = SupportMessage
        fields = ["subject", "message"]
        labels = {
            "subject": "Muammo mavzusi",
            "message": "Nima yuz berdi?",
        }
        widgets = {
            "subject": forms.TextInput(attrs={
                "placeholder": "Masalan: Buyurtma #12 holati noto‘g‘ri",
            }),
            "message": forms.Textarea(attrs={
                "placeholder": "Muammo yoki savolingizni batafsil yozing",
                "rows": "5",
            }),
        }


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Foydalanuvchi nomi",
        widget=forms.TextInput(attrs={
            "autofocus": True,
            "autocomplete": "username",
            "placeholder": "Foydalanuvchi nomi",
        }),
    )
    password = forms.CharField(
        label="Parol",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "autocomplete": "current-password",
            "placeholder": "Parol",
        }),
    )


class MatcherForm(forms.Form):
    purpose = forms.CharField(
        max_length=80,
        label="Nima uchun kerak?",
        widget=forms.TextInput(attrs={
            "placeholder": "Masalan: maktab, sayohat yoki sovg‘a",
            "autocomplete": "off",
        }),
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="Farqi yo‘q",
        label="Qaysi kategoriya?",
    )
    budget = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        label="Byudjet (so‘m)",
        widget=forms.NumberInput(attrs={"placeholder": "Masalan: 300000", "min": "1"}),
    )
    priority = forms.ChoiceField(
        choices=[
            (Product.QualityTier.BUDGET, "Eng hamyonbopi"),
            (Product.QualityTier.BALANCED, "Narx va sifat muvozanati"),
            (Product.QualityTier.PREMIUM, "Yuqoriroq sifat darajasi"),
        ],
        label="Siz uchun eng muhimi",
    )


class ProductReviewForm(forms.ModelForm):
    class Meta:
        model = ProductReview
        fields = ["rating", "usage_note"]
        labels = {"rating": "Mahsulotga baho bering", "usage_note": "Qanday foydasi tegdi?"}
        widgets = {
            "rating": forms.RadioSelect(attrs={"class": "star-rating-input"}),
            "usage_note": forms.Textarea(attrs={
                "placeholder": "Masalan: maktabga olib yuraman",
                "maxlength": "300",
                "rows": "4",
                "required": "required",
            }),
        }


class CheckoutForm(forms.ModelForm):
    branch = forms.ModelChoiceField(
        queryset=Branch.objects.filter(is_active=True),
        required=False,
        label="Qaysi filialdan qabul qilish",
        empty_label="Filialni tanlamayman",
        help_text="Jismoniy olib ketish yoki filialdan yetkazish uchun filialni tanlashingiz mumkin.",
    )
    latitude = forms.DecimalField(
        required=False,
        max_digits=9,
        decimal_places=6,
        min_value=-90,
        max_value=90,
        widget=forms.HiddenInput(),
    )
    longitude = forms.DecimalField(
        required=False,
        max_digits=9,
        decimal_places=6,
        min_value=-180,
        max_value=180,
        widget=forms.HiddenInput(),
    )

    class Meta:
        model = Order
        fields = [
            "customer_name",
            "phone",
            "address",
            "branch",
            "latitude",
            "longitude",
            "payment_method",
        ]
        widgets = {
            "customer_name": forms.TextInput(attrs={"placeholder": "Ismingiz", "autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"placeholder": "+998 90 123 45 67", "autocomplete": "tel"}),
            "address": forms.Textarea(attrs={"placeholder": "Viloyat, shahar/tuman, ko‘cha va uy", "rows": 3, "autocomplete": "street-address"}),
            "payment_method": forms.RadioSelect(attrs={"class": "payment-radio"}),
        }
        labels = {
            "customer_name": "Ism-familiya",
            "phone": "Telefon raqami",
            "address": "Uyga yetkazib berish manzili",
            "payment_method": "Qanday to‘lamoqchisiz?",
        }
        help_texts = {
            "address": "Ko‘cha, uy raqami va xonadonni yozing. Xaritadan tanlasangiz, manzil avtomatik to‘ldiriladi.",
            "payment_method": (
                "Click/Payme tanlansa, buyurtma qabul qilingach operator sizga to‘lov "
                "havolasini yuboradi. Hozir saytda karta ma’lumoti kiritilmaydi."
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["payment_method"].required = False
        self.initial.setdefault("payment_method", Order.PaymentMethod.CASH)
        if user and user.is_authenticated:
            profile = getattr(user, "customer_profile", None)
            if profile:
                self.initial.setdefault("customer_name", profile.customer_name)
                self.initial.setdefault("phone", profile.phone)
                self.initial.setdefault("address", profile.address)
                self.initial.setdefault("latitude", profile.latitude)
                self.initial.setdefault("longitude", profile.longitude)
            else:
                latest_order = (
                    Order.objects.filter(user=user)
                    .order_by("-created_at")
                    .first()
                )
                full_name = user.get_full_name().strip() or user.get_username()
                self.initial.setdefault(
                    "customer_name",
                    latest_order.customer_name if latest_order else full_name,
                )
                if latest_order:
                    self.initial.setdefault("phone", latest_order.phone)
                    self.initial.setdefault("address", latest_order.address)
                    self.initial.setdefault("latitude", latest_order.latitude)
                    self.initial.setdefault("longitude", latest_order.longitude)

    def clean_payment_method(self):
        return self.cleaned_data.get("payment_method") or Order.PaymentMethod.CASH

    def clean(self):
        cleaned_data = super().clean()
        latitude = cleaned_data.get("latitude")
        longitude = cleaned_data.get("longitude")
        if (latitude is None) != (longitude is None):
            raise forms.ValidationError(
                "Xaritadagi manzil to‘liq bo‘lishi uchun nuqtani qaytadan belgilang."
            )
        return cleaned_data

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not re.fullmatch(r"[+()\d\s-]{7,30}", phone):
            raise forms.ValidationError("Telefon raqamini to‘g‘ri kiriting.")
        return phone
