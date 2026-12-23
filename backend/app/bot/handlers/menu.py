"""
Хэндлеры главного меню и навигации по разделам.
"""

import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import User, Institution
from app.bot.keyboards import (
    get_main_menu_keyboard,
    get_back_to_menu_keyboard,
)
from app.utils.geolinks import generate_2gis_link

logger = logging.getLogger(__name__)
router = Router(name="menu")


async def _get_user_with_institution(session: AsyncSession, tg_id: int):
    """Вспомогательная функция: получение пользователя с заведением."""
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    user = result.scalar_one_or_none()
    return user


@router.callback_query(F.data == "menu:back")
async def back_to_menu(callback: CallbackQuery, session: AsyncSession) -> None:
    """Возврат в главное меню."""
    try:
        user = await _get_user_with_institution(session, callback.from_user.id)
        if not user:
            await callback.answer("Сначала /start", show_alert=True)
            return
        
        has_dormitory = bool(user.institution and user.institution.dormitory_address)
        has_chat = bool(user.institution and user.institution.chat_link)
        
        await callback.message.edit_text(
            f"{user.avatar_emoji} <b>Главное меню</b>\n\n"
            f"📚 {user.institution.name if user.institution else ''}\n"
            f"📅 {user.course} курс\n\n"
            f"Выбери раздел:",
            reply_markup=get_main_menu_keyboard(
                has_dormitory=has_dormitory,
                has_chat=has_chat,
            ),
            parse_mode="HTML"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка возврата в меню: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


@router.callback_query(F.data == "menu:groceries")
async def menu_groceries(callback: CallbackQuery, session: AsyncSession) -> None:
    """Раздел «Продуктовые рядом» — ссылка на 2GIS."""
    try:
        user = await _get_user_with_institution(session, callback.from_user.id)
        if not user or not user.institution:
            await callback.answer("Данные не найдены", show_alert=True)
            return
        
        inst = user.institution
        
        if inst.coordinates_lat and inst.coordinates_lon:
            link = generate_2gis_link(
                lat=inst.coordinates_lat,
                lon=inst.coordinates_lon,
                query="продуктовый магазин",
            )
            address_text = f"\n📍 Рядом с: {inst.dormitory_address or 'корпус'}" if inst.dormitory_address else ""
            
            await callback.message.edit_text(
                f"🛒 <b>Продуктовые рядом</b>\n\n"
                f"Открываем карту 2GIS с продуктовыми магазинами "
                f"рядом с твоим заведением.{address_text}\n\n"
                f"👇 Нажми на ссылку:",
                reply_markup=_get_link_keyboard(link, "🗺 Открыть 2GIS"),
                parse_mode="HTML"
            )
        else:
            await callback.message.edit_text(
                "⚠️ К сожалению, координаты для твоего заведения пока не заданы.\n"
                "Но ты можешь поискать на 2GIS вручную:",
                reply_markup=_get_link_keyboard(
                    "https://2gis.ru/lipetsk/search/продуктовый%20магазин",
                    "🗺 Открыть 2GIS"
                ),
                parse_mode="HTML"
            )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка в разделе продуктов: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


@router.callback_query(F.data == "menu:fastfood")
async def menu_fastfood(callback: CallbackQuery, session: AsyncSession) -> None:
    """Раздел «Фастфуд и шаверма» — ссылка на 2GIS."""
    try:
        user = await _get_user_with_institution(session, callback.from_user.id)
        if not user or not user.institution:
            await callback.answer("Данные не найдены", show_alert=True)
            return
        
        inst = user.institution
        
        if inst.coordinates_lat and inst.coordinates_lon:
            link = generate_2gis_link(
                lat=inst.coordinates_lat,
                lon=inst.coordinates_lon,
                query="шаверма фастфуд",
            )
        else:
            link = "https://2gis.ru/lipetsk/search/шаверма"
        
        await callback.message.edit_text(
            "🍔 <b>Фастфуд и шаверма</b>\n\n"
            "Лучшие места рядом с учёбой — на 2GIS!\n"
            "Шаверма, бургеры, стритфуд — всё рядом 🤤",
            reply_markup=_get_link_keyboard(link, "🗺 Найти на 2GIS"),
            parse_mode="HTML"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка в разделе фастфуда: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


@router.callback_query(F.data == "menu:entertainment")
async def menu_entertainment(callback: CallbackQuery, session: AsyncSession) -> None:
    """Раздел «Развлечения» — ссылка на 2GIS."""
    try:
        user = await _get_user_with_institution(session, callback.from_user.id)
        if not user or not user.institution:
            await callback.answer("Данные не найдены", show_alert=True)
            return
        
        inst = user.institution
        
        if inst.coordinates_lat and inst.coordinates_lon:
            link = generate_2gis_link(
                lat=inst.coordinates_lat,
                lon=inst.coordinates_lon,
                query="развлечения кино боулинг",
            )
        else:
            link = "https://2gis.ru/lipetsk/search/развлечения"
        
        await callback.message.edit_text(
            "🎳 <b>Развлечения</b>\n\n"
            "Кино, боулинг, квесты, антикафе — "
            "всё для отдыха после пар!",
            reply_markup=_get_link_keyboard(link, "🗺 Найти на 2GIS"),
            parse_mode="HTML"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка в разделе развлечений: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


@router.callback_query(F.data == "menu:teachers")
async def menu_teachers(callback: CallbackQuery) -> None:
    """Раздел «Педсостав» — заглушка для будущей функциональности."""
    await callback.message.edit_text(
        "👨‍🏫 <b>Педсостав</b>\n\n"
        "Неофициальные отзывы о преподавателях.\n\n"
        "⚠️ Этот раздел скоро откроется!\n"
        "Следи за обновлениями 📢",
        reply_markup=get_back_to_menu_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "menu:students")
async def menu_students(callback: CallbackQuery, session: AsyncSession) -> None:
    """Раздел «Студенты» — список однокашников."""
    try:
        user = await _get_user_with_institution(session, callback.from_user.id)
        if not user:
            await callback.answer("Сначала /start", show_alert=True)
            return
        
        # Получаем список однокашников
        result = await session.execute(
            select(User).where(
                User.institution_id == user.institution_id,
                User.tg_id != user.tg_id,
            ).limit(20)
        )
        classmates = result.scalars().all()
        
        if classmates:
            students_text = "\n".join(
                [f"{s.avatar_emoji} {s.name} — {s.course} курс" for s in classmates]
            )
            await callback.message.edit_text(
                f"👥 <b>Студенты {user.institution.name.split('—')[0].strip()}</b>\n\n"
                f"{students_text}\n\n"
                f"Всего зарегистрировано: {len(classmates)}",
                reply_markup=get_back_to_menu_keyboard(),
                parse_mode="HTML"
            )
        else:
            await callback.message.edit_text(
                f"👥 <b>Студенты</b>\n\n"
                f"Пока никто из твоих однокашников не зарегистрировался.\n"
                f"Поделись ботом — зови друзей! 📢",
                reply_markup=get_back_to_menu_keyboard(),
                parse_mode="HTML"
            )
        
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка в разделе студентов: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


@router.callback_query(F.data == "menu:chat")
async def menu_chat(callback: CallbackQuery, session: AsyncSession) -> None:
    """Раздел «Чат заведения» — ссылка на беседу."""
    try:
        user = await _get_user_with_institution(session, callback.from_user.id)
        if not user or not user.institution or not user.institution.chat_link:
            await callback.message.edit_text(
                "💬 Чат для твоего заведения пока не создан.\n"
                "Но ты можешь предложить его создание!",
                reply_markup=get_back_to_menu_keyboard(),
            )
            await callback.answer()
            return
        
        await callback.message.edit_text(
            f"💬 <b>Чат заведения</b>\n\n"
            f"Присоединяйся к чату {user.institution.name.split('—')[0].strip()}!",
            reply_markup=_get_link_keyboard(user.institution.chat_link, "💬 Открыть чат"),
            parse_mode="HTML"
        )
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка в разделе чата: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


# ============================================================
# Вспомогательные функции
# ============================================================

def _get_link_keyboard(url: str, text: str):
    """Создаёт клавиатуру с одной кнопкой-ссылкой."""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=text, url=url)],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="menu:back")],
    ])
