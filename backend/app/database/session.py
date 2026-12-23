"""
Конфигурация сессии SQLAlchemy для базы данных.
Поддерживает SQLite (для MVP) и PostgreSQL (для production).
"""

import os
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

# URL базы данных из переменных окружения
# По умолчанию — SQLite для разработки
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./sharaga_bot.db"
)

# Создание асинхронного движка
engine = create_async_engine(
    DATABASE_URL,
    echo=os.getenv("DEBUG", "false").lower() == "true",
    # Для SQLite нужна особая настройка
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

# Фабрика асинхронных сессий
async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Генератор сессий для FastAPI (Depends).
    Автоматически закрывает сессию после использования.
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Создание всех таблиц в базе данных."""
    from app.database.models import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
