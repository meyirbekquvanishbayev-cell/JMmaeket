from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from root.models import Category, Product


DEMO_CATALOG = [
    {
        "category": "O‘qish va ish",
        "category_description": "O‘qish va ish kunini tartibli tashkil qilish uchun buyumlar.",
        "products": [
            {
                "name": "A5 kundalik daftar",
                "description": "Qaydlar, darslar va kundalik rejalarni yozib borish uchun ixcham daftar.",
                "price": "24000",
                "stock": 40,
                "use_cases": "maktab, dars, o‘qish, reja, kundalik",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "a5-kundalik-daftar.jpg",
            },
            {
                "name": "Ruchkalar to‘plami — 3 dona",
                "description": "Kundalik yozuvlar va dars uchun uchta sharikli ruchka.",
                "price": "18000",
                "stock": 60,
                "use_cases": "maktab, dars, o‘qish, yozish, ofis",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "ruchkalar-toplami.jpg",
            },
            {
                "name": "Stol usti organizatori",
                "description": "Ruchka, qaychi va mayda buyumlarni bir joyda saqlashga yordam beradi.",
                "price": "55000",
                "stock": 18,
                "use_cases": "ish, o‘qish, stol, tartib, uy",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "stol-organizeri.jpg",
            },
        ],
    },
    {
        "category": "Uy uchun",
        "category_description": "Uyda va kundalik hayotda ishlatish uchun foydali buyumlar.",
        "products": [
            {
                "name": "Termos — 500 ml",
                "description": "Ichimlikni o‘zingiz bilan olib yurish uchun qayta ishlatiladigan termos.",
                "price": "89000",
                "stock": 15,
                "use_cases": "sayohat, ish, o‘qish, ichimlik, yo‘l",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "termos-500ml.jpg",
            },
            {
                "name": "Saqlash qutisi — 12 litr",
                "description": "Uy-ro‘zg‘or buyumlarini yig‘ishtirib, tartibli saqlash uchun quti.",
                "price": "49000",
                "stock": 20,
                "use_cases": "uy, tartib, saqlash, xona",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "saqlash-qutisi.jpg",
            },
            {
                "name": "USB stol chirog‘i",
                "description": "Ish yoki o‘qish stoliga mo‘ljallangan ixcham chiroq.",
                "price": "129000",
                "stock": 8,
                "use_cases": "o‘qish, dars, uy, ish, kechqurun",
                "quality_tier": Product.QualityTier.PREMIUM,
                "image_file": "usb-stol-chirogi.jpg",
            },
        ],
    },
    {
        "category": "Yo‘l va kundalik",
        "category_description": "Shahar ichida yurish, safar va kundalik foydalanish uchun.",
        "products": [
            {
                "name": "Shahar ryukzagi",
                "description": "Kundalik kerakli buyumlarni olib yurish uchun yengil ryukzak.",
                "price": "159000",
                "stock": 10,
                "use_cases": "maktab, sayohat, ish, safar, shahar",
                "quality_tier": Product.QualityTier.PREMIUM,
                "image_file": "shahar-ryukzagi.jpg",
            },
            {
                "name": "Qayta ishlatiladigan suv idishi",
                "description": "Suvni o‘zingiz bilan olib yurish uchun kundalik idish.",
                "price": "42000",
                "stock": 30,
                "use_cases": "sayohat, sport, maktab, ichimlik, yo‘l",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "suv-idishi.jpg",
            },
            {
                "name": "Yelkama sumka",
                "description": "Shahar bo‘ylab yurishda mayda buyumlarni olib yurish uchun ixcham sumka.",
                "price": "79000",
                "stock": 14,
                "use_cases": "sayohat, shahar, kundalik, xarid",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "yelkama-sumka.jpg",
            },
        ],
    },
    {
        "category": "Elektronika va aksessuarlar",
        "category_description": "Telefon va boshqa kundalik qurilmalar uchun aksessuarlar.",
        "products": [
            {
                "name": "Sozlanadigan telefon stendi",
                "description": "Telefonni stol ustida tik yoki yotiq holatda qo‘yish uchun ixcham stend.",
                "price": "39000",
                "stock": 24,
                "use_cases": "telefon, video, stol, ish, o‘qish",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "telefon-stendi.jpg",
            },
            {
                "name": "USB-C kabel",
                "description": "Mos qurilmalarni ulash uchun kundalik USB-C kabel.",
                "price": "29000",
                "stock": 35,
                "use_cases": "telefon, qurilma, safar, kundalik",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "usb-c-kabel.jpg",
            },
        ],
    },
    {
        "category": "Kiyim-kechak",
        "category_description": "Kundalik kiyim va kiyim aksessuarlari.",
        "products": [
            {
                "name": "Sozlanadigan kepka",
                "description": "Orqa tasmasi sozlanadigan, kundalik kiyishga mo‘ljallangan kepka.",
                "price": "65000",
                "stock": 16,
                "use_cases": "kundalik, sayohat, sayr, quyosh",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "sozlanadigan-kepka.jpg",
            },
            {
                "name": "Matoli belbog‘",
                "description": "Uzunligini sozlash mumkin bo‘lgan kundalik matoli belbog‘.",
                "price": "42000",
                "stock": 20,
                "use_cases": "kiyim, kundalik, sayohat",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "matoli-belbog.jpg",
            },
        ],
    },
    {
        "category": "Go‘zallik va parvarish",
        "category_description": "Shaxsiy parvarish va kundalik foydalanish buyumlari.",
        "products": [
            {
                "name": "Kosmetika uchun sayohat sumkachasi",
                "description": "Mayda parvarish buyumlarini yig‘ib yurish uchun fermuarli sumkacha.",
                "price": "48000",
                "stock": 22,
                "use_cases": "parvarish, kosmetika, sayohat, tartib",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "sayohat-sumkachasi.jpg",
            },
            {
                "name": "Kundalik soch tarog‘i",
                "description": "Uyda yoki safarda ishlatish uchun ixcham soch tarog‘i.",
                "price": "18000",
                "stock": 30,
                "use_cases": "parvarish, soch, kundalik, sayohat",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "soch-tarogi.jpg",
            },
        ],
    },
    {
        "category": "Sport va dam olish",
        "category_description": "Jismoniy faollik va bo‘sh vaqt uchun mahsulotlar.",
        "products": [
            {
                "name": "Uzunligi sozlanadigan sakrash arqoni",
                "description": "Uyda yoki ochiq havoda mashq qilish uchun oddiy sakrash arqoni.",
                "price": "35000",
                "stock": 24,
                "use_cases": "sport, mashq, sayr, faollik",
                "quality_tier": Product.QualityTier.BUDGET,
                "image_file": "sakrash-arqoni.jpg",
            },
            {
                "name": "Mashq gilami",
                "description": "Uy sharoitidagi cho‘zilish va pol mashqlari uchun yumshoq gilam.",
                "price": "119000",
                "stock": 10,
                "use_cases": "sport, mashq, uy, cho‘zilish",
                "quality_tier": Product.QualityTier.PREMIUM,
                "image_file": "mashq-gilami.jpg",
            },
        ],
    },
    {
        "category": "Oshxona uchun",
        "category_description": "Ovqat tayyorlash, saqlash va dasturxon uchun buyumlar.",
        "products": [
            {
                "name": "Tushlik konteyneri — 900 ml",
                "description": "Tushlik yoki yengil tamaddini olib yurish uchun qopqoqli konteyner.",
                "price": "54000",
                "stock": 18,
                "use_cases": "oshxona, tushlik, ish, maktab, safar",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "tushlik-konteyneri.jpg",
            },
            {
                "name": "Oziq-ovqat saqlash idishlari — 3 dona",
                "description": "Quruq mahsulot va qolgan ovqatlarni saqlash uchun uchta idish.",
                "price": "72000",
                "stock": 14,
                "use_cases": "oshxona, ovqat, saqlash, uy",
                "quality_tier": Product.QualityTier.BALANCED,
                "image_file": "saqlash-idishlari.jpg",
            },
        ],
    },
    {
        "category": "Maktab va o‘quv",
        "category_description": "Maktab, kurs va o‘quv ishlari uchun kundalik buyumlar.",
        "products": [
            {"name": "Paketli kundalik bloknot", "description": "Qisqa qaydlar, uy vazifasi va reja uchun ixcham bloknot.", "price": "20000", "stock": 45, "use_cases": "maktab, dars, reja, o‘qish", "quality_tier": Product.QualityTier.BUDGET, "image_file": "a5-kundalik-daftar.jpg"},
            {"name": "Qalam va ruchka to‘plami", "description": "Yozish va chizish uchun rangli kundalik ruchkalar to‘plami.", "price": "26000", "stock": 38, "use_cases": "maktab, yozish, chizish, o‘qish", "quality_tier": Product.QualityTier.BUDGET, "image_file": "ruchkalar-toplami.jpg"},
            {"name": "Daftar uchun stol tashkilotchisi", "description": "Daftar, ruchka va o‘quv jihozlarini tartibli saqlaydi.", "price": "59000", "stock": 16, "use_cases": "maktab, stol, o‘qish, tartib", "quality_tier": Product.QualityTier.BALANCED, "image_file": "stol-organizeri.jpg"},
            {"name": "Maktab uchun termos", "description": "Maktabga ichimlikni issiq yoki sovuq holatda olib borish uchun termos.", "price": "94000", "stock": 20, "use_cases": "maktab, ichimlik, yo‘l, dars", "quality_tier": Product.QualityTier.BALANCED, "image_file": "termos-500ml.jpg"},
            {"name": "Uy vazifasi uchun USB chiroq", "description": "Kechgi o‘qish va uy vazifasi uchun yorqin stol chirog‘i.", "price": "135000", "stock": 11, "use_cases": "maktab, o‘qish, uy vazifasi, stol", "quality_tier": Product.QualityTier.PREMIUM, "image_file": "usb-stol-chirogi.jpg"},
            {"name": "Kichik maktab sumkasi", "description": "Daftar va mayda o‘quv buyumlari uchun ixcham sumka.", "price": "139000", "stock": 13, "use_cases": "maktab, dars, kundalik, sayohat", "quality_tier": Product.QualityTier.BALANCED, "image_file": "shahar-ryukzagi.jpg"},
            {"name": "Bolalar suv idishi", "description": "Maktab va mashg‘ulotga chidamli qayta ishlatiladigan idish.", "price": "45000", "stock": 28, "use_cases": "maktab, ichimlik, sport, bolalar", "quality_tier": Product.QualityTier.BUDGET, "image_file": "suv-idishi.jpg"},
            {"name": "Tushlik sumkasi", "description": "Tushlikni maktab yoki ishga olib borish uchun konteynerli sumka.", "price": "57000", "stock": 19, "use_cases": "maktab, tushlik, ish, safar", "quality_tier": Product.QualityTier.BALANCED, "image_file": "tushlik-konteyneri.jpg"},
        ],
    },
    {
        "category": "Texnika va qurilmalar",
        "category_description": "Telefon, kompyuter va kundalik qurilmalar uchun qulay aksessuarlar.",
        "products": [
            {"name": "Stolga telefon tutgichi", "description": "Video qo‘ng‘iroq va kontent ko‘rish uchun telefon tutgichi.", "price": "43000", "stock": 26, "use_cases": "telefon, stol, video, ish", "quality_tier": Product.QualityTier.BUDGET, "image_file": "telefon-stendi.jpg"},
            {"name": "Tez quvvat USB-C kabeli", "description": "Kundalik foydalanish uchun mos, mustahkam USB-C kabel.", "price": "33000", "stock": 42, "use_cases": "telefon, zaryad, qurilma, safar", "quality_tier": Product.QualityTier.BALANCED, "image_file": "usb-c-kabel.jpg"},
            {"name": "Quvvat stendi to‘plami", "description": "Telefon va mayda qurilmalarni tartibli quvvatlash uchun stend.", "price": "69000", "stock": 17, "use_cases": "telefon, stol, quvvat, tartib", "quality_tier": Product.QualityTier.BALANCED, "image_file": "telefon-stendi.jpg"},
            {"name": "Kundalik data kabeli", "description": "Ma’lumot uzatish va quvvatlash uchun ixcham USB-C kabel.", "price": "24500", "stock": 50, "use_cases": "telefon, kompyuter, kabel, safar", "quality_tier": Product.QualityTier.BUDGET, "image_file": "usb-c-kabel.jpg"},
            {"name": "USB stol yoritgichi", "description": "USB orqali ishlaydigan ixcham ish va o‘qish yoritgichi.", "price": "124000", "stock": 9, "use_cases": "ish, o‘qish, stol, usb", "quality_tier": Product.QualityTier.PREMIUM, "image_file": "usb-stol-chirogi.jpg"},
            {"name": "Qurilmalar uchun yelkama sumka", "description": "Mayda elektronika va kabellarni alohida saqlash uchun sumka.", "price": "84000", "stock": 12, "use_cases": "telefon, kabel, safar, elektronika", "quality_tier": Product.QualityTier.BALANCED, "image_file": "yelkama-sumka.jpg"},
            {"name": "Sayohat USB to‘plami", "description": "Safarda kabel, telefon stendi va mayda aksessuarlar uchun to‘plam.", "price": "99000", "stock": 14, "use_cases": "sayohat, telefon, elektronika, yo‘l", "quality_tier": Product.QualityTier.BALANCED, "image_file": "yelkama-sumka.jpg"},
            {"name": "Ixcham stol aksessuari", "description": "Kabel va mayda qurilmalarni stol ustida tartibli saqlash.", "price": "52000", "stock": 21, "use_cases": "stol, texnika, tartib, ish", "quality_tier": Product.QualityTier.BALANCED, "image_file": "stol-organizeri.jpg"},
        ],
    },
    {
        "category": "Sayohat va safar",
        "category_description": "Shahar va uzoq yo‘l uchun qulay sumka, idish va aksessuarlar.",
        "products": [
            {"name": "Kattaroq sayohat ryukzagi", "description": "Bir necha kunlik safar uchun katta hajmli ryukzak.", "price": "249000", "stock": 7, "use_cases": "sayohat, safar, yo‘l, kiyim", "quality_tier": Product.QualityTier.PREMIUM, "image_file": "shahar-ryukzagi.jpg"},
            {"name": "Yon qism yelkama sumka", "description": "Pasport, telefon va mayda buyumlar uchun qulay yelkama sumka.", "price": "76000", "stock": 18, "use_cases": "sayohat, shahar, pasport, kundalik", "quality_tier": Product.QualityTier.BALANCED, "image_file": "yelkama-sumka.jpg"},
            {"name": "Sayohat kosmetika sumkasi", "description": "Parvarish buyumlarini safarda alohida saqlash uchun sumkacha.", "price": "51000", "stock": 23, "use_cases": "sayohat, kosmetika, parvarish, tartib", "quality_tier": Product.QualityTier.BALANCED, "image_file": "sayohat-sumkachasi.jpg"},
            {"name": "Sovuq ichimlik termoslari", "description": "Safar davomida ichimlikni saqlash uchun 500 ml termos.", "price": "92000", "stock": 17, "use_cases": "sayohat, ichimlik, avtomobil, yo‘l", "quality_tier": Product.QualityTier.BALANCED, "image_file": "termos-500ml.jpg"},
            {"name": "Safar suv idishi", "description": "Avtobus, poezd yoki shahar yo‘li uchun suv idishi.", "price": "47000", "stock": 31, "use_cases": "sayohat, suv, yo‘l, sport", "quality_tier": Product.QualityTier.BUDGET, "image_file": "suv-idishi.jpg"},
            {"name": "Quyoshdan kepka", "description": "Sayohat va ochiq havoda boshni quyoshdan himoyalovchi kepka.", "price": "68000", "stock": 19, "use_cases": "sayohat, quyosh, sayr, ochiq havoda", "quality_tier": Product.QualityTier.BALANCED, "image_file": "sozlanadigan-kepka.jpg"},
            {"name": "Uzoq yo‘l belbog‘i", "description": "Safar kiyimida qulaylik yaratadigan matoli belbog‘.", "price": "46000", "stock": 16, "use_cases": "sayohat, kiyim, safar, kundalik", "quality_tier": Product.QualityTier.BUDGET, "image_file": "matoli-belbog.jpg"},
            {"name": "Soch uchun sayohat parvarishi", "description": "Sayohatda sochni tartibli saqlash uchun ixcham to‘plam.", "price": "22000", "stock": 34, "use_cases": "soch, sayohat, parvarish, safar", "quality_tier": Product.QualityTier.BUDGET, "image_file": "soch-tarogi.jpg"},
        ],
    },
    {
        "category": "Uy va tartib",
        "category_description": "Uy jihozlarini tartibli saqlash, dekor va kundalik qulaylik uchun.",
        "products": [
            {"name": "Katta saqlash qutisi", "description": "Kiyim, o‘yinchoq yoki sezilarli buyumlarni saqlash uchun katta quti.", "price": "79000", "stock": 13, "use_cases": "uy, saqlash, tartib, xona", "quality_tier": Product.QualityTier.BALANCED, "image_file": "saqlash-qutisi.jpg"},
            {"name": "Xona uchun saqlash idishlari", "description": "Mayda buyumlar va jihozlarni uyda tartibli saqlash uchun idishlar.", "price": "78000", "stock": 12, "use_cases": "uy, idish, tartib, saqlash", "quality_tier": Product.QualityTier.BALANCED, "image_file": "saqlash-idishlari.jpg"},
            {"name": "Oshxona tartib to‘plami", "description": "Ma’lum o‘lkalarni saqlash va oshxonani tartibli qilish uchun to‘plam.", "price": "74000", "stock": 15, "use_cases": "oshxona, uy, saqlash, tartib", "quality_tier": Product.QualityTier.BALANCED, "image_file": "saqlash-idishlari.jpg"},
            {"name": "Stol uchun kichik organayzer", "description": "Mayda buyumlar va stol jihozlari uchun ixcham organayzer.", "price": "48000", "stock": 25, "use_cases": "uy, stol, tartib, ish", "quality_tier": Product.QualityTier.BUDGET, "image_file": "stol-organizeri.jpg"},
            {"name": "Uy parvarish sumkasi", "description": "Mayda parvarish va uy buyumlarini bir joyda saqlash uchun sumka.", "price": "53000", "stock": 18, "use_cases": "uy, parvarish, tartib, saqlash", "quality_tier": Product.QualityTier.BALANCED, "image_file": "sayohat-sumkachasi.jpg"},
            {"name": "Uy mashq gilami", "description": "Uy sharoitidagi sport mashqlari va cho‘zilish uchun gilam.", "price": "115000", "stock": 11, "use_cases": "uy, mashq, sport, gilam", "quality_tier": Product.QualityTier.PREMIUM, "image_file": "mashq-gilami.jpg"},
            {"name": "Ochiq mashq arqoni", "description": "Sport maydonchasi yoki uy atrofida mashq qilish uchun arqon.", "price": "38000", "stock": 22, "use_cases": "sport, mashq, uy, ochiq havoda", "quality_tier": Product.QualityTier.BUDGET, "image_file": "sakrash-arqoni.jpg"},
            {"name": "Sovg‘a uchun kundalik daftar", "description": "Sovg‘a, reja va shaxsiy qaydlar uchun chiroyli kundalik.", "price": "28000", "stock": 32, "use_cases": "sovg‘a, daftar, kundalik, o‘qish", "quality_tier": Product.QualityTier.BUDGET, "image_file": "a5-kundalik-daftar.jpg"},
        ],
    },
]


class Command(BaseCommand):
    help = "JMmarket uchun namuna kategoriya va mahsulotlarni qo‘shadi."

    def handle(self, *args, **options):
        category_count = 0
        product_count = 0
        for category_data in DEMO_CATALOG:
            category, created = Category.objects.get_or_create(
                name=category_data["category"],
                defaults={"description": category_data["category_description"]},
            )
            category_count += int(created)
            for product_data in category_data["products"]:
                product, created = Product.objects.get_or_create(
                    category=category,
                    name=product_data["name"],
                    defaults={
                        "description": product_data["description"],
                        "price": product_data["price"],
                        "stock": product_data["stock"],
                        "use_cases": product_data["use_cases"],
                        "quality_tier": product_data["quality_tier"],
                    },
                )
                product_count += int(created)
                image_path = Path(settings.BASE_DIR) / "root" / "static" / "root" / "products" / product_data["image_file"]
                if image_path.is_file() and not product.image_url:
                    product.image_url = f"/static/root/products/{product_data['image_file']}"
                    product.save(update_fields=["image_url"])

        self.stdout.write(self.style.SUCCESS(
            f"Namuna katalog tayyor: {category_count} ta yangi kategoriya, "
            f"{product_count} ta yangi mahsulot qo‘shildi."
        ))
