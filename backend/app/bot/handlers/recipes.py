"""
Хэндлеры раздела «Рецепты для общаги».
Показывает список рецептов и карточки с деталями.
"""

import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import User, Recipe, Institution
from app.bot.keyboards import (
    get_recipes_list_keyboard,
    get_recipe_detail_keyboard,
    get_back_to_menu_keyboard,
)
from app.utils.geolinks import generate_2gis_link

logger = logging.getLogger(__name__)
router = Router(name="recipes")


@router.callback_query(F.data == "menu:recipes")
async def show_recipes_list(callback: CallbackQuery, session: AsyncSession) -> None:
    """Показывает список всех рецептов."""
    try:
        user = await _get_user(callback.from_user.id, session)
        if not user:
            await callback.answer("Сначала /start", show_alert=True)
            return
        
        # Получаем все рецепты
        result = await session.execute(
            select(Recipe).order_by(Recipe.price_per_portion)
        )
        recipes = result.scalars().all()
        
        if not recipes:
            await callback.message.edit_text(
                "🍳 <b>Рецепты для общаги</b>\n\n"
                "Пока нет рецептов. Скоро добавим!",
                reply_markup=get_back_to_menu_keyboard(),
                parse_mode="HTML"
            )
            await callback.answer()
            return
        
        # Формируем список рецептов для клавиатуры
        recipes_data = [
            {
                "id": r.id,
                "title": r.title,
                "price_per_portion": r.price_per_portion,
            }
            for r in recipes
        ]
        
        await callback.message.edit_text(
            "🍳 <b>Рецепты для общаги</b>\n\n"
            "Бюджетные и простые блюда для студентов!\n"
            f"Всего рецептов: {len(recipes)}\n\n"
            "Выбери рецепт 👇",
            reply_markup=get_recipes_list_keyboard(recipes_data),
            parse_mode="HTML"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка показа списка рецептов: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


@router.callback_query(F.data.startswith("recipe:2gis:"))
async def recipe_open_2gis(callback: CallbackQuery, session: AsyncSession) -> None:
    """Открывает 2GIS для поиска продуктов к рецепту."""
    try:
        recipe_id = int(callback.data.split(":")[2])
        
        # Получаем рецепт
        result = await session.execute(
            select(Recipe).where(Recipe.id == recipe_id)
        )
        recipe = result.scalar_one_or_none()
        
        if not recipe:
            await callback.answer("Рецепт не найден", show_alert=True)
            return
        
        # Получаем координаты (из привязанного заведения или дефолтные)
        lat, lon = 52.6025, 39.501267  # ЛГТУ по умолчанию
        
        if recipe.institution and recipe.institution.coordinates_lat:
            lat = recipe.institution.coordinates_lat
            lon = recipe.institution.coordinates_lon
        
        link = generate_2gis_link(
            lat=lat,
            lon=lon,
            query=recipe.nearest_store_query,
        )
        
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🗺 Открыть 2GIS", url=link)],
            [InlineKeyboardButton(text="⬅️ К рецепту", callback_data=f"recipe:{recipe_id}")],
        ])
        
        await callback.message.edit_text(
            f"🛒 <b>Найти продукты для:</b>\n"
            f"{recipe.title}\n\n"
            f"📍 Поиск: {recipe.nearest_store_query}\n"
            f"Откроется 2GIS с картой рядом с общагой",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка открытия 2GIS для рецепта: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


@router.callback_query(F.data.startswith("recipe:"))
async def show_recipe_detail(callback: CallbackQuery, session: AsyncSession) -> None:
    """Показывает детальную карточку рецепта."""
    try:
        recipe_id = int(callback.data.split(":")[1])
        
        # Получаем рецепт
        result = await session.execute(
            select(Recipe).where(Recipe.id == recipe_id)
        )
        recipe = result.scalar_one_or_none()
        
        if not recipe:
            await callback.answer("Рецепт не найден", show_alert=True)
            return
        
        # Формируем текст карточки
        ingredients_text = "\n".join([
            f"  • {ing['name']} ({ing['quantity']}) — <b>{ing['price']}₽</b>"
            for ing in recipe.ingredients_json
        ])
        
        tags_text = " ".join(recipe.tags_json) if recipe.tags_json else ""
        
        has_coords = bool(
            recipe.institution and 
            recipe.institution.coordinates_lat and 
            recipe.institution.coordinates_lon
        )
        
        text = (
            f"🍳 <b>{recipe.title}</b>\n\n"
            f"📝 <b>Ингредиенты:</b>\n{ingredients_text}\n\n"
            f"💰 Итого: <b>{recipe.total_price}₽</b>\n"
            f"🍽 Порций: <b>{recipe.portions_count}</b>\n"
            f"💵 За порцию: <b>{recipe.price_per_portion}₽</b>\n\n"
            f"👨‍🍳 <b>Приготовление:</b>\n{recipe.instructions}\n\n"
            f"🏷 {tags_text}"
        )
        
        await callback.message.edit_text(
            text,
            reply_markup=get_recipe_detail_keyboard(recipe_id, has_coords=has_coords),
            parse_mode="HTML"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка показа рецепта: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


# ============================================================
# Вспомогательные функции
# ============================================================

async def _get_user(tg_id: int, session: AsyncSession) -> User | None:
    """Получение пользователя по Telegram ID."""
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    return result.scalar_one_or_none()
