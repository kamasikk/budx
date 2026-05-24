@echo off
chcp 65001 >nul
title БудМаг — Запуск сайту
color 0A

echo.
echo  ╔══════════════════════════════════════╗
echo  ║        БудМаг — Інтернет магазин     ║
echo  ╚══════════════════════════════════════╝
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  ❌ Python не знайдено!
    echo  📥 Завантажте Python з: https://python.org/downloads
    echo  ⚠️  При встановленні відмітьте "Add Python to PATH"
    pause
    exit
)

echo  ✅ Python знайдено
echo.

:: Install dependencies
echo  📦 Встановлення залежностей...
pip install -r requirements.txt -q
echo  ✅ Залежності встановлені
echo.

:: Migrate database
echo  🗄️  Налаштування бази даних...
python manage.py migrate --run-syncdb -v 0
echo  ✅ База даних готова
echo.

:: Seed data (only first time)
if not exist db.sqlite3.seeded (
    echo  🌱 Заповнення товарами...
    python seed_data.py
    echo seeded > db.sqlite3.seeded
    echo.
)

:: Open browser
echo  🌐 Відкриваю браузер...
timeout /t 2 /nobreak >nul
start http://127.0.0.1:8000

echo.
echo  ╔══════════════════════════════════════════════════╗
echo  ║  🟢 Сайт запущено!                              ║
echo  ║                                                  ║
echo  ║  Магазин:    http://127.0.0.1:8000               ║
echo  ║  Адмін:      http://127.0.0.1:8000/admin         ║
echo  ║  Логін:      admin                               ║
echo  ║  Пароль:     admin123                            ║
echo  ║                                                  ║
echo  ║  Щоб зупинити — натисніть Ctrl+C                ║
echo  ╚══════════════════════════════════════════════════╝
echo.

:: Start server
python manage.py runserver

pause
