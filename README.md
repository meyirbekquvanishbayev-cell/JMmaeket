# JMmarket

JMmarket — Django asosidagi o‘zbek tilidagi universial onlayn do‘kon.

## Boshlash

```bash
python -m venv .venv
source .venv/bin/activate
pip install django
python manage.py migrate
python manage.py seed_demo_catalog
python manage.py createsuperuser
python manage.py runserver
```

Sayt: http://127.0.0.1:8000/

Admin panel: http://127.0.0.1:8000/admin/

## Xususiyatlar

- 51 namunali mahsulot va 12 kategoriya
- Mahsulot rasmi, narxi, chegirma narxi va ombor qoldig‘i
- Savat, buyurtma, to‘lov usuli va yetkazib berish manzili
- Esri xarita va filial markerlari
- Ro‘yxatdan o‘tish, profil va buyurtmalar tarixi
- Har bir mahsulot uchun ochiq izoh va baho
- Admin panelda mahsulot, buyurtma, filial, mijoz, ombor va sotuv nazorati
