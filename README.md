# JMmarket

Django asosida tayyorlangan, o‘zbek tilidagi kichik internet-do‘kon. Hozirgi versiyada mahsulot katalogi, qidiruv, kategoriya filtri, savat, buyurtma formasi, foydalanuvchi hisobi va “Menga mosini top” tavsiya yordamchisi bor. To‘lov onlayn amalga oshmaydi; buyurtma ma’lumotlari admin panelda saqlanadi.

## Ishga tushirish

Loyihada `.venv` nomli Python virtual muhiti mavjud. Asosiy papkada terminal ochib, quyidagi buyruqlarni bajaring:

```bash
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo_catalog
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

Sayt: http://127.0.0.1:8000/  
Admin panel: http://127.0.0.1:8000/admin/

Namuna katalogda 8 ta kategoriya va 19 ta mahsulot bor. Bular saytni ko‘rish va tavsiya yordamchisini sinab ko‘rish uchun namunalar; admin paneldan haqiqiy mahsulotlaringizga almashtiring. seed_demo_catalog buyrug‘ini qayta ishlatsangiz, mavjud mahsulotlarni o‘zgartirmaydi, faqat yetishmayotgan namunalarni qo‘shadi.

Admin panelga kirgach, mahsulotlarning nomi, narxi, rasmi, tavsifi va ombordagi sonini o‘zgartiring. Rasmni **Kompyuterdan rasm yuklash** maydonidan tanlang yoki internetdagi rasm manzilini kiriting. Chegirma berish uchun oddiy narxdan past narxni **Chegirmadagi narx** maydoniga kiriting. Tavsiya yordamchisi yaxshi ishlashi uchun **Qanday holatda kerak bo‘ladi?** (masalan, maktab, sayohat, sovg‘a) va **Tavsiya darajasi** maydonlarini ham to‘ldiring. Admin bosh sahifasida yangi buyurtmalar, savdo ko‘rsatkichlari va omborda 5 yoki undan kam qolgan mahsulotlar ko‘rinadi. Buyurtmada holat o‘zgarishlari saqlanadi; sana bo‘yicha sotuv hisobotida faqat yetkazilgan buyurtmalar savdo hisoblanadi. Buyurtmalar ro‘yxatidan bir nechtasini tanlab, holatini ommaviy yangilash yoki Excel’da ochiladigan CSV faylga chiqarish mumkin. Har bir ombor qoldig‘i o‘zgarishi **Ombor harakatlari** jurnalida yoziladi.

Xodim qo‘shish uchun admin paneldagi **Foydalanuvchilar** bo‘limidan hisob yarating va **Xodimlar uchun ruxsatlar** (is staff) belgisini yoqing. So‘ng **Guruhlar** bo‘limida mavjud **Buyurtmalar menejeri**, **Katalog menejeri** yoki **Ombor xodimi** guruhlaridan keraklisini tayinlang. Bu guruhlar migratsiya bajarilganda avtomatik yaratiladi; superuser ularga a’zo qo‘shishi mumkin.

## Buyurtma qanday ishlaydi?

Mahsulotlar savatga brauzer sessiyasida yig‘iladi. Mijoz ism, telefon va manzilini kiritib buyurtma yuborganda buyurtma admin panelga yoziladi va ombordagi mahsulot soni kamayadi. Ro‘yxatdan o‘tgan mijozning buyurtmasi profiliga ham bog‘lanadi; mehmon xaridor ham buyurtma bera oladi.

Foydalanuvchi nomi va parol bilan ro‘yxatdan o‘tish mumkin; email so‘ralmaydi. Profil sahifasida shu hisob bilan berilgan buyurtmalar ko‘rinadi. Buyurtma holatini admin panelda **Yetkazildi** deb o‘zgartirgach, xaridor buyurtma tasdiqlash sahifasiga qaytib, mahsulotni qanday ishlatgani haqida baho va qisqa fikr qoldira oladi. Bu fikrlar mahsulot sahifasida ko‘rinadi.

Kirish qilgan mijoz buyurtma formasida avval saqlangan ism, telefon va manzilni avtomatik ko‘radi. Birinchi buyurtmada kiritilgan ma’lumotlar keyingi buyurtmalar uchun hisobiga saqlanadi; forma ichida ularni istalgan vaqtda yangilash mumkin. Mehmon sifatida buyurtma berish ham davom etadi.

Buyurtma berishda yetkazib berish manzilini interaktiv xaritada bosib belgilash mumkin. Bu ixtiyoriy; yozma manzil baribir kiritiladi. Belgilangan nuqta buyurtmaga va mijozning saqlangan ma’lumotlariga saqlanadi, admin paneldagi buyurtmadan OpenStreetMap’da ochish mumkin. Mijoz naqd pulni yetkazishda to‘lash, kuryer terminali bo‘lsa bank kartasi bilan to‘lash yoki operator yuboradigan Click/Payme havolasini kutishni tanlashi mumkin. Hozirgi versiya karta ma’lumotlarini olmaydi va onlayn pul yechmaydi; Click/Payme integratsiyasi uchun savdogar hisob ma’lumotlari va rasmiy to‘lov provayderi ulanishi kerak. To‘lov haqiqatan tasdiqlangandan keyingina admin panelda “To‘langan” deb belgilang. Sotuv hisobotida faqat yetkazilgan va to‘lovi tasdiqlangan buyurtmalar tushum bo‘lib hisoblanadi.

## Papkalar

- `root/models.py` — kategoriya, mahsulot va buyurtma ma’lumotlari.
- `root/views.py` — katalog, savat va buyurtma amallari.
- `root/templates/root/` — sayt sahifalari.
- `root/static/root/style.css` — moslashuvchan sayt dizayni.
- `root/migrations/` — ma’lumotlar bazasi migratsiyalari.
