"""
Хэндлер команды /start — приветствие и начало регистрации.
"""

import logging

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import User
from app.bot.states import RegistrationStates
from app.bot.keyboards import get_category_keyboard, get_main_menu_keyboard

logger = logging.getLogger(__name__)
router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession) -> None:
    """
    Обработчик команды /start.
    Проверяет, зарегистрирован ли пользователь, и направляет дальше.
    """
    try:
        tg_id = message.from_user.id
        
        # Проверяем, есть ли пользователь в БД
        result = await session.execute(
            select(User).where(User.tg_id == tg_id)
        )
        user = result.scalar_one_or_none()
        
        if user:
            # Пользователь уже зарегистрирован — показываем главное меню
            await message.answer(
                f"С возвращением, {user.avatar_emoji} {user.name}!\n\n"
                f"📚 {user.institution.name if user.institution else 'Неизвестно'}\n"
                f"📅 {user.course} курс\n\n"
                f"Выбери раздел:",
                reply_markup=get_main_menu_keyboard()
            )
        else:
            # Новый пользователь — начинаем регистрацию
            await message.answer(
                "🎓 <b>Шарага Бот</b>\n\n"
                "Твой гид по студенческой жизни Липецка!\n\n"
                "🛒 Дешёвые продукты рядом с общагой\n"
                "🍔 Фастфуд и шаверма\n"
                "🍳 Рецепты для общаги\n"
                "👥 Однокашники\n\n"
                "───────────────\n"
                "Давай познакомимся! Как тебя зовут?\n"
                "(напиши имя или никнейм)",
                parse_mode="HTML"
            )
            # Устанавливаем состояние ожидания имени
            # (state устанавливается через FSM context в main.py)
            
    except Exception as e:
        logger.error(f"Ошибка в /start: {e}")
        await message.answer(
            "⚠️ Произошла ошибка. Попробуй /start ещё раз."
        )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Обработчик команды /help — справка по боту."""
    await message.answer(
        "📖 <b>Помощь — Шарага Бот</b>\n\n"
        "/start — Начать сначала\n"
        "/menu — Главное меню\n"
        "/recipes — Рецепты для общаги\n"
        "/help — Эта справка\n\n"
        "Если что-то сломалось — жми /start",
        parse_mode="HTML"
    )


@router.message(Command("menu"))
async def cmd_menu(message: Message, session: AsyncSession) -> None:
    """Обработчик команды /menu — быстрый переход в главное меню."""
    tg_id = message.from_user.id
    
    result = await session.execute(
        select(User).where(User.tg_id == tg_id)
    )
    user = result.scalar_one_or_none()
    
    if user:
        has_dormitory = bool(user.institution and user.institution.dormitory_address)
        has_chat = bool(user.institution and user.institution.chat_link)
        
        await message.answer(
            f"{user.avatar_emoji} <b>Главное меню</b>\n\n"
            f"📚 {user.institution.name if user.institution else ''}\n"
            f"📅 {user.course} курс",
            reply_markup=get_main_menu_keyboard(
                has_dormitory=has_dormitory,
                has_chat=has_chat,
            ),
            parse_mode="HTML"
        )
    else:
        await message.answer(
            "Сначала нужно зарегистрироваться!\nЖми /start"
        )
