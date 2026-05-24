import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'budmag.settings')
django.setup()

from shop.models import Category, Product
from django.contrib.auth.models import User

# Admin user
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@budmag.ua', 'admin123')
    print("✅ Адмін створений: логін=admin, пароль=admin123")

# Categories
cats = [
    ('Цегла та блоки', 'cegla-ta-bloki', '🧱', 'Будівельна та облицювальна цегла'),
    ('Дерево та пиломатеріали', 'derevo', '🪵', 'Дошки, брус, фанера, ДСП'),
    ('Цемент та суміші', 'cement', '🏗️', 'Цемент, пісок, бетон, шпаклівка'),
    ('Покрівля', 'pokrivlya', '🏠', 'Черепиця, металочерепиця, руберойд'),
    ('Металовироби', 'metalovirobi', '🔩', 'Арматура, труби, куточок, кріплення'),
    ('Утеплення та ізоляція', 'uteplennya', '🧊', 'Мінвата, пінопласт, пінофол'),
]
cat_objs = {}
for name, slug, icon, desc in cats:
    cat, _ = Category.objects.get_or_create(slug=slug, defaults={'name': name, 'icon': icon, 'description': desc})
    cat_objs[slug] = cat
    print(f"  📁 {icon} {name}")

# Products
products = [
    # Цегла
    ('cegla-ta-bloki', 'Цегла будівельна М-100', 'cegla-m100', 'Повнотіла цегла для зведення несучих стін. Висока міцність та морозостійкість.', 8.50, 'шт', True, True, 'Хіт', '🧱'),
    ('cegla-ta-bloki', 'Цегла облицювальна жовта', 'cegla-oblic', 'Декоративна облицювальна цегла жовтого кольору для фасадів.', 15.00, 'шт', True, False, 'Новинка', '🟡'),
    ('cegla-ta-bloki', 'Блок газобетонний 600×300×200', 'gazobeton-blok', 'Легкий і теплий газобетонний блок для перегородок і зовнішніх стін.', 65.00, 'шт', True, True, '', '⬜'),
    ('cegla-ta-bloki', 'Блок керамзитобетонний', 'keramzit-blok', 'Керамзитобетонний блок — легкий, теплий, міцний.', 45.00, 'шт', True, False, '', '🟫'),
    # Дерево
    ('derevo', 'Дошка обрізна 50×150×6000', 'doshka-50x150', 'Соснова обрізна дошка першого сорту. Ідеально для перекриттів та опалубки.', 320.00, 'шт', True, True, 'Акція', '🪵'),
    ('derevo', 'Брус 100×100×6000', 'brus-100x100', 'Сосновий брус для стропільних конструкцій та каркасного будівництва.', 580.00, 'шт', True, True, '', '🟤'),
    ('derevo', 'Фанера ФСФ 2440×1220 мм, 10 мм', 'fanera-10mm', 'Вологостійка фанера для опалубки, підлоги та меблів.', 680.00, 'шт', True, False, 'Топ', '📋'),
    ('derevo', 'Вагонка соснова 12×96×3000', 'vagоnka-sosna', 'Сортова вагонка для внутрішнього оздоблення саун та лазень.', 95.00, 'пог.м', True, False, '', '🍂'),
    # Цемент
    ('cement', 'Цемент ПЦ 500 (25 кг)', 'cement-500', 'Портландцемент марки 500 для фундаментів, стяжок та відповідальних конструкцій.', 185.00, 'мішок', True, True, 'Хіт', '🏗️'),
    ('cement', 'Пісок кварцовий (50 кг)', 'pisok-kvarcovyi', 'Мийтий кварцовий пісок для розчинів та штукатурки.', 85.00, 'мішок', True, False, '', '🟡'),
    ('cement', 'Штукатурка гіпсова (30 кг)', 'shtukaturka-gipsova', 'Готова гіпсова суміш для внутрішнього штукатурення стін та стелі.', 265.00, 'мішок', True, True, '', '⬜'),
    ('cement', 'Плиточний клей C1 (25 кг)', 'kley-plytkovyi', 'Універсальний плиточний клей для керамічної плитки та мозаїки.', 195.00, 'мішок', True, False, 'Новинка', '🔲'),
    # Покрівля
    ('pokrivlya', 'Металочерепиця Монтеррей (1 м²)', 'metalocherepycia', 'Сталева металочерепиця з полімерним покриттям. Колір — вишня.', 320.00, 'м²', True, True, 'Хіт', '🏠'),
    ('pokrivlya', 'Профнастил ПС-20 (1 м²)', 'profnastyl-ps20', 'Оцинкований профнастил для покрівлі та огорож.', 195.00, 'м²', True, False, '', '〰️'),
    ('pokrivlya', 'Руберойд РКК-350 (10 м²)', 'ruberoid-rkk', 'Рулонний покрівельний матеріал для плоских покрівель.', 285.00, 'рул', True, False, '', '🖤'),
    # Металовироби
    ('metalovirobi', 'Арматура А500С діаметр 12мм (1 м)', 'armatura-12', 'Ребриста арматура класу А500С для армування фундаментів та монолітних конструкцій.', 38.00, 'м.п.', True, True, 'Топ', '🔗'),
    ('metalovirobi', 'Труба профільна 40×40×2мм (6 м)', 'truba-profylna', 'Квадратна профільна труба для металоконструкцій та навісів.', 420.00, 'шт', True, False, '', '📏'),
    ('metalovirobi', 'Саморізи 4.2×75 (200 шт)', 'samorvizi-75', 'Оцинковані саморізи по металу для кріплення профілів та листів.', 65.00, 'уп', True, True, 'Акція', '🔩'),
    # Утеплення
    ('uteplennya', 'Мінвата 100 мм (1 м²)', 'minvata-100', 'Мінеральна вата ROCKWOOL для утеплення стін та покрівель. Негорюча.', 195.00, 'м²', True, True, 'Хіт', '🧊'),
    ('uteplennya', 'Пінопласт ПСБ-С-25 (50 мм)', 'pinoplast-50mm', 'Утеплювач пінополістирол для фасадів та підлог товщиною 50 мм.', 145.00, 'м²', True, False, '', '⬜'),
]

for cat_slug, name, slug, desc, price, unit, available, featured, badge, emoji in products:
    Product.objects.get_or_create(slug=slug, defaults={
        'category': cat_objs[cat_slug],
        'name': name, 'description': desc, 'price': price,
        'unit': unit, 'available': available, 'featured': featured,
        'badge': badge, 'emoji': emoji,
    })
    print(f"  {emoji} {name} — {price} ₴/{unit}")

print("\n✅ База даних заповнена!")
print("🌐 Відкрийте браузер: http://127.0.0.1:8000")
print("⚙️  Адмін панель: http://127.0.0.1:8000/admin")
print("   Логін: admin | Пароль: admin123")
