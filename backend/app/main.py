"""
Главный файл приложения "Шарага Бот".
Запускает Telegram-бота (Aiogram 3) и FastAPI-сервер для Mini App.
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.database.session import init_db
from app.database.init_db import init_database
from app.bot.handlers import start, registration, menu, recipes
from app.api.routes import router as api_router

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================

# Настройки логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# Токен бота из переменных окружения
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Настройки сервера
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))


# ============================================================
# FASTAPI ПРИЛОЖЕНИЕ (для Mini App API)
# ============================================================

app = FastAPI(
    title="Шарага Бот API",
    description="API для Telegram Mini App «Шарага Бот» — студенческий гид по Липецку",
    version="1.0.0",
)

# CORS для Telegram WebApp
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В production заменить на конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем API-роуты
app.include_router(api_router, prefix="/api")


@app.get("/")
async def root():
    """Корневой эндпоинт — проверка работоспособности."""
    return {
        "status": "ok",
        "app": "Шарага Бот",
        "version": "1.0.0",
    }


@app.get("/health")
async def health_check():
    """Health check для мониторинга."""
    return {"status": "healthy"}


# ============================================================
# TELEGRAM БОТ (Aiogram 3)
# ============================================================

def create_bot() -> tuple[Bot, Dispatcher]:
    """Создаёт и настраивает экземпляр бота и диспетчера."""
    
    if not BOT_TOKEN:
        raise ValueError(
            "❌ BOT_TOKEN не установлен! "
            "Установите переменную окружения BOT_TOKEN."
        )
    
    # Создаём бота
    bot = Bot(token=BOT_TOKEN)
    
    # Создаём диспетчер с FSM-хранилищем в памяти
    # (Для production использовать Redis: RedisStorage)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Подключаем роутеры хэндлеров
    dp.include_router(start.router)
    dp.include_router(registration.router)
    dp.include_router(menu.router)
    dp.include_router(recipes.router)
    
    return bot, dp


async def start_bot(bot: Bot, dp: Dispatcher) -> None:
    """Запуск polling для Telegram-бота."""
    logger.info("🤖 Запускаем Telegram-бота...")
    
    # Удаляем webhook (на случай если был установлен)
    await bot.delete_webhook(drop_pending_updates=True)
    
    # Запускаем polling
    await dp.start_polling(bot)


# ============================================================
# ТОЧКА ВХОДА
# ============================================================

async def on_startup() -> None:
    """Действия при старте приложения."""
    logger.info("🚀 Инициализация базы данных...")
    await init_database()
    logger.info("✅ База данных готова!")


async def main() -> None:
    """
    Главная функция: запускает FastAPI и Telegram-бота параллельно.
    """
    # Инициализация БД
    await on_startup()
    
    # Создаём бота
    bot, dp = create_bot()
    
    # Запускаем FastAPI и бота параллельно
    logger.info(f"🌐 FastAPI сервер запускается на {HOST}:{PORT}")
    
    config = uvicorn.Config(
        app,
        host=HOST,
        port=PORT,
        log_level="info",
    )
    server = uvicorn.Server(config)
    
    # Параллельный запуск
    await asyncio.gather(
        server.serve(),
        start_bot(bot, dp),
    )


if __name__ == "__main__":
    asyncio.run(main())
