"""
URL configuration for apps project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from root.forms import LoginForm
from root import views
from root.admin import admin_site

urlpatterns = [
    path('admin/', admin_site.urls),
    path('', views.home, name='home'),
    path('kirish/', auth_views.LoginView.as_view(
        template_name='root/login.html',
        authentication_form=LoginForm,
        redirect_authenticated_user=True,
    ), name='login'),
    path('royxatdan-otish/', views.register, name='register'),
    path('chiqish/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('profil/', views.profile, name='profile'),
    path('mahsulotlar/', views.product_list, name='products'),
    path('menga-mos/', views.product_matcher, name='product_matcher'),
    path('mahsulot/<int:pk>/', views.product_detail, name='product_detail'),
    path('savat/', views.cart_detail, name='cart'),
    path('savat/qoshish/<int:pk>/', views.cart_add, name='cart_add'),
    path('savat/yangilash/<int:pk>/', views.cart_update, name='cart_update'),
    path('savat/ochirish/<int:pk>/', views.cart_remove, name='cart_remove'),
    path('buyurtma/', views.checkout, name='checkout'),
    path('buyurtma/tasdiq/<uuid:review_key>/', views.order_success, name='order_success'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
