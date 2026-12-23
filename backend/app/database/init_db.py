"""
Скрипт инициализации базы данных.
Заполняет таблицу Institution всеми учебными заведениями Липецка
и добавляет базовые рецепты для общаги.
"""

import asyncio
import logging

from sqlalchemy import select

from app.database.session import engine, async_session_factory
from app.database.models import Base, Institution, InstitutionType, Recipe

logger = logging.getLogger(__name__)

# ============================================================
# ДАННЫЕ О УЧЕБНЫХ ЗАВЕДЕНИЯХ ЛИПЕЦКА
# ============================================================

INSTITUTIONS_DATA = [
    # === ВУЗы (высшее образование) ===
    {
        "name": "ЛГТУ — Липецкий государственный технический университет",
        "type": InstitutionType.VUZ,
        "dormitory_address": "ул. Московская, 30 / Студенческий городок, 14",
        "coordinates_lat": 52.6025,
        "coordinates_lon": 39.501267,
        "chat_link": None,
    },
    {
        "name": "ЛГПУ — Липецкий государственный педагогический университет им. П.П. Семенова-Тян-Шанского",
        "type": InstitutionType.VUZ,
        "dormitory_address": "ул. Салтыкова-Щедрина, 154 и 156",
        "coordinates_lat": 52.6050,
        "coordinates_lon": 39.5960,
        "chat_link": None,
    },
    {
        "name": "Финансовый университет при Правительстве РФ (Липецкий филиал)",
        "type": InstitutionType.VUZ,
        "dormitory_address": None,
        "coordinates_lat": 52.6100,
        "coordinates_lon": 39.5900,
        "chat_link": None,
    },
    {
        "name": "РАНХиГС (Липецкий филиал)",
        "type": InstitutionType.VUZ,
        "dormitory_address": None,
        "coordinates_lat": 52.6080,
        "coordinates_lon": 39.5850,
        "chat_link": None,
    },
    {
        "name": "Воронежский институт МВД России (Липецкий филиал)",
        "type": InstitutionType.VUZ,
        "dormitory_address": None,
        "coordinates_lat": 52.6120,
        "coordinates_lon": 39.5780,
        "chat_link": None,
    },
    # === СПО (колледжи и техникумы) ===
    {
        "name": "Липецкий металлургический колледж",
        "type": InstitutionType.SPO,
        "dormitory_address": None,
        "coordinates_lat": 52.6150,
        "coordinates_lon": 39.5700,
        "chat_link": None,
    },
    {
        "name": "Липецкий колледж индустрии сервиса",
        "type": InstitutionType.SPO,
        "dormitory_address": None,
        "coordinates_lat": 52.6070,
        "coordinates_lon": 39.5920,
        "chat_link": None,
    },
    {
        "name": "Липецкий колледж транспорта и дорожного хозяйства",
        "type": InstitutionType.SPO,
        "dormitory_address": None,
        "coordinates_lat": 52.6000,
        "coordinates_lon": 39.6000,
        "chat_link": None,
    },
    {
        "name": "Липецкий медицинский колледж",
        "type": InstitutionType.SPO,
        "dormitory_address": None,
        "coordinates_lat": 52.6090,
        "coordinates_lon": 39.5870,
        "chat_link": None,
    },
    {
        "name": "Липецкий индустриально-строительный колледж",
        "type": InstitutionType.SPO,
        "dormitory_address": None,
        "coordinates_lat": 52.6040,
        "coordinates_lon": 39.5950,
        "chat_link": None,
    },
    {
        "name": "Университетский колледж ЛГТУ",
        "type": InstitutionType.SPO,
        "dormitory_address": "Студенческий городок, 14",
        "coordinates_lat": 52.6025,
        "coordinates_lon": 39.501267,
        "chat_link": None,
    },
    {
        "name": "Липецкий областной колледж искусств",
        "type": InstitutionType.SPO,
        "dormitory_address": None,
        "coordinates_lat": 52.6060,
        "coordinates_lon": 39.5980,
        "chat_link": None,
    },
]

# ============================================================
# БАЗА РЕЦЕПТОВ ДЛЯ ОБЩАГИ (ЦЕНЫ ЛИПЕЦК 2026)
# ============================================================

RECIPES_DATA = [
    {
        "title": "Гречка по-студенчески с курицей",
        "ingredients_json": [
            {"name": "Гречка", "quantity": "800 г", "price": 85},
            {"name": "Куриные голени", "quantity": "1 кг", "price": 260},
            {"name": "Лук репчатый", "quantity": "1 кг", "price": 45},
            {"name": "Масло подсолнечное", "quantity": "маленькая бутылка", "price": 90},
        ],
        "instructions": (
            "Обжарить лук до золотистости. Засыпать промытую гречку, "
            "залить водой (1:2). Тушить под крышкой 15 мин. В конце добавить "
            "курицу, специи, тушить ещё 20 мин."
        ),
        "image_url": None,
        "total_price": 480,
        "portions_count": 4,
        "price_per_portion": 120,
        "tags_json": ["#сытно", "#наужин"],
        "nearest_store_query": "продуктовый магазин",
        "institution_name": "ЛГТУ — Липецкий государственный технический университет",
    },
    {
        "title": "Доширак-Апгрейд (без плиты)",
        "ingredients_json": [
            {"name": "Лапша быстрого приготовления", "quantity": "большая пачка", "price": 65},
            {"name": "Яйца С1", "quantity": "10 шт.", "price": 120},
            {"name": "Сосиски бюджетные", "quantity": "6 шт.", "price": 160},
            {"name": "Сыр ломтиковый", "quantity": "упаковка", "price": 110},
        ],
        "instructions": (
            "Заварить лапшу. Отдельно сварить яйцо и сосиску "
            "(или обжарить). Добавить в лапшу, сверху положить сыр."
        ),
        "image_url": None,
        "total_price": 455,
        "portions_count": 2,
        "price_per_portion": 225,
        "tags_json": ["#за5минут", "#безплиты"],
        "nearest_store_query": "продуктовый магазин",
        "institution_name": "ЛГПУ — Липецкий государственный педагогический университет им. П.П. Семенова-Тян-Шанского",
    },
    {
        "title": "Студенческий плов из куриных голеней",
        "ingredients_json": [
            {"name": "Рис", "quantity": "1 кг", "price": 110},
            {"name": "Куриные голени", "quantity": "1 кг", "price": 260},
            {"name": "Морковь", "quantity": "1 кг", "price": 55},
            {"name": "Лук", "quantity": "1 кг", "price": 45},
            {"name": "Приправа для плова", "quantity": "1 пакетик", "price": 60},
        ],
        "instructions": (
            "Обжарить лук и морковь до мягкости. Добавить нарезанные голени, "
            "обжарить 10 минут. Засыпать промытый рис, залить водой на 2 см выше риса. "
            "Добавить приправу, тушить под крышкой на медленном огне 25-30 минут."
        ),
        "image_url": None,
        "total_price": 530,
        "portions_count": 5,
        "price_per_portion": 106,
        "tags_json": ["#назавтрак", "#обед", "#ужин"],
        "nearest_store_query": "продуктовый магазин",
        "institution_name": "ЛГТУ — Липецкий государственный технический университет",
    },
]


async def seed_institutions() -> None:
    """Заполняет таблицу institutions данными о учебных заведениях."""
    async with async_session_factory() as session:
        # Проверяем, есть ли уже данные
        result = await session.execute(select(Institution).limit(1))
        existing = result.scalar_one_or_none()
        
        if existing:
            logger.info("Таблица institutions уже заполнена, пропускаем.")
            return

        for data in INSTITUTIONS_DATA:
            institution = Institution(**data)
            session.add(institution)

        await session.commit()
        logger.info(f"✅ Добавлено {len(INSTITUTIONS_DATA)} учебных заведений.")


async def seed_recipes() -> None:
    """Заполняет таблицу recipes базовыми рецептами."""
    async with async_session_factory() as session:
        # Проверяем, есть ли уже данные
        result = await session.execute(select(Recipe).limit(1))
        existing = result.scalar_one_or_none()
        
        if existing:
            logger.info("Таблица recipes уже заполнена, пропускаем.")
            return

        # Получаем ID заведений для привязки рецептов
        all_institutions = await session.execute(select(Institution))
        institutions_map = {
            inst.name: inst.id 
            for inst in all_institutions.scalars().all()
        }

        for data in RECIPES_DATA:
            institution_name = data.pop("institution_name")
            institution_id = institutions_map.get(institution_name)
            
            recipe = Recipe(institution_id=institution_id, **data)
            session.add(recipe)

        await session.commit()
        logger.info(f"✅ Добавлено {len(RECIPES_DATA)} рецептов.")


async def init_database() -> None:
    """
    Главная функция инициализации БД.
    Создаёт таблицы и заполняет начальными данными.
    """
    logger.info("🚀 Начинаем инициализацию базы данных...")
    
    # Создаём таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Таблицы созданы.")

    # Заполняем данными
    await seed_institutions()
    await seed_recipes()
    
    logger.info("🎉 Инициализация базы данных завершена!")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(init_database())
