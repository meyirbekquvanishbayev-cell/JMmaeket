from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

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


def wrap_label(text, max_chars=18):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:3]


def make_product_svg(product_name, category_name):
    from html import escape

    name_lower = product_name.lower()
    if any(word in name_lower for word in ("daftar", "bloknot")):
        icon = '<rect x="240" y="170" width="320" height="390" rx="34" fill="#fffaf4" stroke="#18130f" stroke-width="18"/><path d="M280 220h240M280 280h240M280 340h240M280 400h240M280 460h240" stroke="#d66a1f" stroke-width="12"/>'
    elif any(word in name_lower for word in ("ruchka", "qalam")):
        icon = '<g transform="rotate(-38 400 360)"><rect x="360" y="150" width="80" height="430" rx="40" fill="#c62f25"/><rect x="360" y="150" width="80" height="120" rx="40" fill="#d66a1f"/><path d="M360 520l40 100 40-100z" fill="#18130f"/></g>'
    elif any(word in name_lower for word in ("termos", "suv", "ichimlik", "idish")):
        icon = '<rect x="300" y="210" width="200" height="380" rx="55" fill="#edf4e8" stroke="#18130f" stroke-width="18"/><rect x="350" y="150" width="100" height="85" rx="25" fill="#d66a1f"/><path d="M330 330h140" stroke="#d66a1f" stroke-width="18"/>'
    elif any(word in name_lower for word in ("ryukzak", "sumka", "sumkachasi", "yelkama")):
        icon = '<path d="M220 330q0-150 180-150t180 150v260H220z" fill="#d66a1f" stroke="#18130f" stroke-width="18"/><path d="M300 330v-70q0-50 100-50t100 50v70" fill="none" stroke="#18130f" stroke-width="18"/><rect x="280" y="410" width="240" height="110" rx="18" fill="#fffaf4" stroke="#18130f" stroke-width="12"/>'
    elif any(word in name_lower for word in ("kabel", "usb")):
        icon = '<path d="M210 390h380" stroke="#18130f" stroke-width="55" stroke-linecap="round"/><rect x="150" y="340" width="100" height="100" rx="15" fill="#d66a1f"/><rect x="550" y="340" width="100" height="100" rx="15" fill="#c62f25"/>'
    elif any(word in name_lower for word in ("kepka", "belbog")):
        icon = '<path d="M210 390q190-180 380 0v90H210z" fill="#d66a1f" stroke="#18130f" stroke-width="18"/><path d="M590 480q100 20 120 70H560z" fill="#c62f25" stroke="#18130f" stroke-width="18"/>'
    elif any(word in name_lower for word in ("gilam", "mashq")):
        icon = '<rect x="170" y="220" width="460" height="360" rx="45" fill="#d66a1f" stroke="#18130f" stroke-width="18" transform="rotate(-8 400 400)"/><path d="M230 350q170 100 340 0M230 430q170 100 340 0" fill="none" stroke="#fffaf4" stroke-width="12"/>'
    elif any(word in name_lower for word in ("arqon", "sakrash")):
        icon = '<path d="M220 520q180-360 360 0" fill="none" stroke="#c62f25" stroke-width="28" stroke-linecap="round"/><circle cx="220" cy="520" r="35" fill="#18130f"/><circle cx="580" cy="520" r="35" fill="#18130f"/>'
    elif any(word in name_lower for word in ("telefon", "stend", "stol")):
        icon = '<rect x="260" y="170" width="280" height="420" rx="35" fill="#edf4e8" stroke="#18130f" stroke-width="18"/><rect x="300" y="220" width="200" height="310" rx="18" fill="#18130f"/><circle cx="400" cy="560" r="18" fill="#d66a1f"/>'
    elif any(word in name_lower for word in ("quti", "qutisi", "organayzer", "organizer")):
        icon = '<rect x="210" y="260" width="380" height="330" rx="28" fill="#d66a1f" stroke="#18130f" stroke-width="18"/><rect x="210" y="260" width="380" height="90" rx="28" fill="#ed8b38" stroke="#18130f" stroke-width="18"/><path d="M350 250h100v-55H350z" fill="#fffaf4" stroke="#18130f" stroke-width="12"/>'
    elif any(word in name_lower for word in ("tarog", "tarogi", "soch")):
        icon = '<rect x="390" y="150" width="70" height="430" rx="35" fill="#d66a1f" stroke="#18130f" stroke-width="18"/><path d="M300 560l100-170 100 170" fill="none" stroke="#18130f" stroke-width="18"/>'
    else:
        icon = '<circle cx="400" cy="360" r="210" fill="#d66a1f" stroke="#18130f" stroke-width="18"/><path d="M300 390l70 70 140-170" fill="none" stroke="#fffaf4" stroke-width="32" stroke-linecap="round" stroke-linejoin="round"/>'

    label_lines = wrap_label(product_name)
    label_svg = "".join(
        f'<text x="400" y="{650 + index * 42}" text-anchor="middle" fill="#18130f" font-family="Arial,sans-serif" font-size="34" font-weight="700">{escape(line)}</text>'
        for index, line in enumerate(label_lines)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">
<rect width="800" height="800" rx="48" fill="#f6efe4"/>
<rect x="35" y="35" width="730" height="730" rx="38" fill="#fffaf4" stroke="#e1cfbb" stroke-width="8"/>
<text x="400" y="105" text-anchor="middle" fill="#a64020" font-family="Arial,sans-serif" font-size="24" font-weight="700">{escape(category_name.upper())}</text>
{icon}
{label_svg}
</svg>'''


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
                image_dir = Path(settings.BASE_DIR) / "root" / "static" / "root" / "products" / "named"
                image_dir.mkdir(parents=True, exist_ok=True)
                image_slug = slugify(product_data["name"]) or f"mahsulot-{product.pk}"
                image_path = image_dir / f"{image_slug}.svg"
                if not image_path.is_file():
                    image_path.write_text(
                        make_product_svg(product_data["name"], category_data["category"]),
                        encoding="utf-8",
                    )
                if not product.uploaded_image and not product.image_url:
                    real_image = (
                        Path(settings.BASE_DIR)
                        / "root"
                        / "static"
                        / "root"
                        / "products"
                        / "real"
                        / f"real-{product.pk:03d}.jpg"
                    )
                    if real_image.is_file():
                        product.image_url = (
                            f"/static/root/products/real/real-{product.pk:03d}.jpg"
                        )
                    else:
                        product.image_url = f"/static/root/products/named/{image_slug}.svg"
                    product.save(update_fields=["image_url"])

        self.stdout.write(self.style.SUCCESS(
            f"Namuna katalog tayyor: {category_count} ta yangi kategoriya, "
            f"{product_count} ta yangi mahsulot qo‘shildi."
        ))
