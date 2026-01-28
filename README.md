# 🚗 AutoRia Scraper

Тестове завдання: Python-скрапер оголошень з сайту **auto.ria.com**.  
Проєкт збирає інформацію про автомобілі, зберігає її у базу даних PostgreSQL та коректно оновлює вже існуючі записи.

---

## 📌 Опис проєкту

Застосунок виконує такі дії:

- 🔎 Парсить сторінки з вживаними автомобілями AutoRia
- 📄 Збирає посилання з кількох сторінок результатів
- 🚗 Переходить на кожне оголошення та витягує:
  - URL оголошення
  - Заголовок
  - Ціну (USD)
  - Пробіг
  - VIN та номер авто (за наявності)
  - Зображення
- 🗄️ Зберігає дані у **PostgreSQL**
- ♻️ Оновлює записи, якщо автомобіль вже є в базі
- 🐳 Повністю запускається через **Docker Compose**

---

## 🧱 Використані технології

- Python 3
- Playwright
- BeautifulSoup
- SQLAlchemy
- PostgreSQL
- Docker / Docker Compose

---

## 📁 Структура проєкту
autoriascraper/
│
├── app/
│ ├── main.py # Точка входу
│ ├── config.py # Налаштування та env
│ ├── db.py # Підключення до БД
│ ├── models.py # Моделі SQLAlchemy
│ ├── repository.py # Логіка збереження / upsert
│ └── scraper/
│ ├── listing.py # Збір посилань
│ └── details.py # Парсинг сторінки авто
│
├── dumps/ # SQL-дампи БД
├── scripts/
│ └── dump_db.sh # Скрипт створення дампа
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md

---

## ⚙️ Змінні середовища

Створи файл `.env` на основі `.env.example`:

```env
POSTGRES_DB=autoria
POSTGRES_USER=autoria
POSTGRES_PASSWORD=autoria
POSTGRES_HOST=db
POSTGRES_PORT=5432

AUTORIA_START_URL=https://auto.ria.com/uk/car/used/
MAX_CONCURRENCY=4
▶️ Запуск проєкту
1. Збірка Docker-контейнерів
docker compose build
2. Запуск застосунку
docker compose up app

Під час запуску застосунок:

очікує готовності PostgreSQL

збирає оголошення

зберігає або оновлює дані

коректно завершує роботу

🗃️ Перевірка даних у базі

Підключення до PostgreSQL:

docker compose exec db psql -U autoria -d autoria

Приклад SQL-запиту:

SELECT id, url, title, price_usd, odometer, datetime_found
FROM cars
ORDER BY id DESC
LIMIT 5;
💾 Створення дампа бази даних
docker compose exec db pg_dump -U autoria -d autoria > dumps/autoria_dump.sql
🧠 Особливості реалізації

Реалізовано upsert-логіку:

якщо автомобіль уже існує → оновлюються лише змінені поля

Скрапер стійкий до відсутніх або неповних даних

База даних ініціалізується автоматично

Проєкт підходить для періодичного запуску (cron)

✅ Статус проєкту

Проєкт повністю робочий та готовий до перевірки
Тестувався через Docker Compose на Windows