"""
SQLAlchemy модели для базы данных "Шарага Бот".
Содержит модели Institution, User, Recipe.
"""

import enum
from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    String, Integer, Float, Text, DateTime, Enum, ForeignKey, JSON, Boolean
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Базовый класс для всех моделей."""
    pass


class InstitutionType(str, enum.Enum):
    """Тип учебного заведения."""
    VUZ = "vuz"   # Высшее учебное заведение
    SPO = "spo"   # Среднее профессиональное образование


class Institution(Base):
    """
    Модель учебного заведения (ВУЗ или колледж/техникум).
    Содержит информацию о заведении, адресе общаги и координатах для 2GIS.
    """
    __tablename__ = "institutions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, comment="Название заведения")
    type: Mapped[InstitutionType] = mapped_column(
        Enum(InstitutionType), nullable=False, comment="Тип: ВУЗ или СПО"
    )
    chat_link: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="Ссылка на чат заведения (Telegram/VK)"
    )
    dormitory_address: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="Адрес общежития"
    )
    coordinates_lat: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, comment="Широта для 2GIS"
    )
    coordinates_lon: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, comment="Долгота для 2GIS"
    )

    # Связи
    users: Mapped[List["User"]] = relationship("User", back_populates="institution")
    recipes: Mapped[List["Recipe"]] = relationship("Recipe", back_populates="institution")

    def __repr__(self) -> str:
        return f"<Institution(id={self.id}, name='{self.name}', type={self.type})>"


class User(Base):
    """
    Модель пользователя (студента).
    Хранит данные из Telegram и информацию об учёбе.
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(
        Integer, unique=True, nullable=False, index=True, comment="Telegram user ID"
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="Имя или никнейм")
    institution_id: Mapped[int] = mapped_column(
        ForeignKey("institutions.id"), nullable=False, comment="ID учебного заведения"
    )
    course: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Курс обучения (1-6)"
    )
    avatar_emoji: Mapped[str] = mapped_column(
        String(10), nullable=False, comment="Эмодзи-аватарка"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Связи
    institution: Mapped["Institution"] = relationship("Institution", back_populates="users")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, tg_id={self.tg_id}, name='{self.name}')>"


class Recipe(Base):
    """
    Модель рецепта для общаги.
    Содержит ингредиенты с ценами, инструкцию и привязку к заведению.
    """
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, comment="Название рецепта")
    ingredients_json: Mapped[dict] = mapped_column(
        JSON, nullable=False,
        comment="JSON: [{name: str, price: int, quantity: str}]"
    )
    instructions: Mapped[str] = mapped_column(Text, nullable=False, comment="Инструкция по приготовлению")
    image_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, comment="URL изображения блюда"
    )
    total_price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Общая стоимость ингредиентов в рублях"
    )
    portions_count: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Количество порций"
    )
    price_per_portion: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Стоимость одной порции в рублях"
    )
    tags_json: Mapped[list] = mapped_column(
        JSON, nullable=False, default=list, comment="JSON: [теги]"
    )
    institution_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("institutions.id"), nullable=True, comment="Привязка к заведению"
    )
    nearest_store_query: Mapped[str] = mapped_column(
        String(255), default="продуктовый магазин",
        comment="Поисковый запрос для 2GIS"
    )

    # Связи
    institution: Mapped[Optional["Institution"]] = relationship("Institution", back_populates="recipes")

    def __repr__(self) -> str:
        return f"<Recipe(id={self.id}, title='{self.title}', price={self.total_price}₽)>"
