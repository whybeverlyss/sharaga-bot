# 🎓 Шарага Бот — Telegram Mini App

**Гиперлокальный продукт для студентов Липецка.**
Дешёвая еда, навигация, рецепты для общаги, общение — всё в одном боте.

---

## 📱 Возможности

- 🛒 **Продуктовые рядом** — поиск магазинов через 2GIS рядом с общагой
- 🍔 **Фастфуд и шаверма** — ближайшие точки общепита
- 🎳 **Развлечения** — кино, боулинг, квесты рядом
- 👨‍🏫 **Педсостав** — неофициальные отзывы о преподавателях
- 👥 **Студенты** — список зарегистрированных однокашников
- 💬 **Чат заведения** — ссылки на Telegram/VK беседы
- 🍳 **Рецепты для общаги** — бюджетные блюда с расчётом стоимости

---

## 🛠 Технологический стек

### Backend
| Технология | Назначение |
|---|---|
| Python 3.11+ | Язык |
| Aiogram 3.x | Telegram Bot Framework |
| FastAPI | API для Mini App |
| SQLAlchemy 2.0 | ORM для БД |
| SQLite / PostgreSQL | База данных |

### Frontend
| Технология | Назначение |
|---|---|
| React 18 + TypeScript | UI фреймворк |
| TailwindCSS 4 | Стилизация |
| Framer Motion | Анимации |
| Lucide React | Иконки |
| @telegram-apps/sdk | Telegram интеграция |

---

## 📁 Структура проекта

```
├── backend/                    # Python Backend
│   ├── app/
│   │   ├── main.py            # Точка входа (FastAPI + Bot)
│   │   ├── api/
│   │   │   └── routes.py      # REST API для Mini App
│   │   ├── bot/
│   │   │   ├── states.py      # FSM-состояния
│   │   │   ├── keyboards.py   # Inline-клавиатуры
│   │   │   └── handlers/
│   │   │       ├── start.py       # /start, /help
│   │   │       ├── registration.py # FSM регистрация
│   │   │       ├── menu.py        # Главное меню
│   │   │       └── recipes.py     # Раздел рецептов
│   │   ├── database/
│   │   │   ├── models.py      # SQLAlchemy модели
│   │   │   ├── session.py     # Сессия БД
│   │   │   └── init_db.py     # Инициализация + seed
│   │   └── utils/
│   │       └── geolinks.py    # 2GIS ссылки
│   ├── requirements.txt
│   └── .env.example
│
├── src/                        # React Frontend
│   ├── App.tsx                # Главный компонент
│   ├── main.tsx               # Точка входа
│   ├── index.css              # Глобальные стили
│   ├── components/
│   │   ├── RecipeCard.tsx     # Карточка рецепта
│   │   ├── RecipeList.tsx     # Список рецептов
│   │   └── MainMenu.tsx       # Главное меню
│   ├── data/
│   │   └── recipes.ts         # Демо-данные
│   ├── types/
│   │   └── index.ts           # TypeScript типы
│   └── utils/
│       └── geolinks.ts        # 2GIS утилиты
│
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.js
```

---

## 🚀 Быстрый старт

### Backend

```bash
cd backend

# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Установить зависимости
pip install -r requirements.txt

# Скопировать .env и заполнить
cp .env.example .env
# Вписать BOT_TOKEN от @BotFather

# Запустить (инициализирует БД + запускает бота + FastAPI)
python -m app.main
```

### Frontend

```bash
# Установить зависимости (из корня проекта)
npm install

# Запуск dev-сервера
npm run dev

# Сборка для production
npm run build
```

---

## 🗄 База данных

### Модели

- **Institution** — учебное заведение (ВУЗ/СПО) с координатами
- **User** — зарегистрированный студент
- **Recipe** — рецепт с ингредиентами и ценами

### Инициализация

При первом запуске автоматически:
1. Создаются все таблицы
2. Загружаются 12 учебных заведений Липецка
3. Загружаются 3 базовых рецепта с липецкими ценами 2026

---

## 🗺 Интеграция с 2GIS

Ссылки на 2GIS генерируются функцией `generate_2gis_link()`:

```python
# Backend (Python)
from app.utils.geolinks import generate_2gis_link

url = generate_2gis_link(
    lat=52.6025,
    lon=39.501267,
    query="продуктовый магазин"
)
```

```typescript
// Frontend (TypeScript)
import { generate2GISLink, openStoreSearch } from './utils/geolinks';

const url = generate2GISLink(52.6025, 39.501267, 'Чижик');
openStoreSearch(52.6025, 39.501267, 'продуктовый магазин');
```

---

## 📊 Учебные заведения в базе

### ВУЗы
1. ЛГТУ — Липецкий государственный технический университет
2. ЛГПУ — Липецкий государственный педагогический университет
3. Финансовый университет при Правительстве РФ
4. РАНХиГС (Липецкий филиал)
5. Воронежский институт МВД России

### СПО
1. Липецкий металлургический колледж
2. Липецкий колледж индустрии сервиса
3. Липецкий колледж транспорта и дорожного хозяйства
4. Липецкий медицинский колледж
5. Липецкий индустриально-строительный колледж
6. Университетский колледж ЛГТУ
7. Липецкий областной колледж искусств

---

## 🎨 UI/UX

- **Тёмная тема** по умолчанию (как в Telegram)
- **Адаптивность** под мобильные экраны (320px+)
- **CSS-переменные** Telegram WebApp для нативного вида
- **Анимации** через Framer Motion (плавные переходы)
- **Эмодзи** вместо иконок для лёгкости

---

## 🔐 Переменные окружения

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен Telegram-бота от @BotFather |
| `DATABASE_URL` | URL базы данных (SQLite по умолчанию) |
| `HOST` | Хост сервера (0.0.0.0) |
| `PORT` | Порт сервера (8000) |
| `DEBUG` | Режим отладки (true/false) |
| `TWO_GIS_API_KEY` | API-ключ 2GIS (опционально) |

---

## 📝 Лицензия

Проект создан для студентов Липецка. Используйте свободно 🎓
