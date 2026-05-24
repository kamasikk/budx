#!/bin/bash
echo ""
echo "╔══════════════════════════════════════╗"
echo "║        БудМаг — Інтернет магазин     ║"
echo "╚══════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python не знайдено! Встановіть Python 3: https://python.org"
    exit 1
fi

echo "✅ Python знайдено"
echo ""
echo "📦 Встановлення залежностей..."
pip3 install -r requirements.txt -q
echo "✅ Залежності встановлені"
echo ""
echo "🗄️  Налаштування бази даних..."
python3 manage.py migrate --run-syncdb -v 0
echo "✅ База даних готова"
echo ""

if [ ! -f db.sqlite3.seeded ]; then
    echo "🌱 Заповнення товарами..."
    python3 seed_data.py
    touch db.sqlite3.seeded
    echo ""
fi

echo "🌐 Відкриваю браузер..."
sleep 2
open http://127.0.0.1:8000 2>/dev/null || xdg-open http://127.0.0.1:8000 2>/dev/null &

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║  🟢 Сайт запущено!                              ║"
echo "║                                                  ║"
echo "║  Магазин:    http://127.0.0.1:8000               ║"
echo "║  Адмін:      http://127.0.0.1:8000/admin         ║"
echo "║  Логін:      admin | Пароль: admin123            ║"
echo "║  Зупинити: Ctrl+C                               ║"
echo "╚══════════════════════════════════════════════════╝"
echo ""

python3 manage.py runserver
