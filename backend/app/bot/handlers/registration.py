"""
Хэндлеры FSM-регистрации пользователя.
Пошаговый процесс: имя → категория → заведение → курс → аватар.
"""

import logging

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import User, Institution, InstitutionType
from app.bot.states import RegistrationStates
from app.bot.keyboards import (
    get_category_keyboard,
    get_institution_keyboard,
    get_course_keyboard,
    get_avatar_keyboard,
    get_main_menu_keyboard,
)

logger = logging.getLogger(__name__)
router = Router(name="registration")


# ============================================================
# ШАГ 1: Ввод имени
# ============================================================

@router.message(RegistrationStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext) -> None:
    """Обработка введённого имени пользователя."""
    try:
        name = message.text.strip()
        
        # Валидация имени
        if len(name) < 2 or len(name) > 50:
            await message.answer(
                "⚠️ Имя должно быть от 2 до 50 символов.\n"
                "Попробуй ещё раз:"
            )
            return
        
        # Сохраняем имя в FSM-контекст
        await state.update_data(name=name)
        
        # Переходим к выбору категории
        await message.answer(
            f"Приятно познакомиться, {name}! 😊\n\n"
            f"Ты учишься в ВУЗе или колледже?",
            reply_markup=get_category_keyboard()
        )
        await state.set_state(RegistrationStates.choosing_category)
        
    except Exception as e:
        logger.error(f"Ошибка при обработке имени: {e}")
        await message.answer("⚠️ Что-то пошло не так. Попробуй ещё раз.")


# ============================================================
# ШАГ 2: Выбор категории (ВУЗ / СПО)
# ============================================================

@router.callback_query(RegistrationStates.choosing_category, F.data.startswith("category:"))
async def process_category(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    """Обработка выбора категории учебного заведения."""
    try:
        category = callback.data.split(":")[1]  # "vuz" или "spo"
        inst_type = InstitutionType.VUZ if category == "vuz" else InstitutionType.SPO
        
        # Сохраняем категорию
        await state.update_data(category=category)
        
        # Получаем список заведений выбранной категории
        result = await session.execute(
            select(Institution).where(Institution.type == inst_type)
        )
        institutions = result.scalars().all()
        
        if not institutions:
            await callback.answer("Заведения не найдены", show_alert=True)
            return
        
        # Показываем список заведений
        await callback.message.edit_text(
            "Выбери своё учебное заведение:",
            reply_markup=get_institution_keyboard(institutions)
        )
        await state.set_state(RegistrationStates.choosing_institution)
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка при выборе категории: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


# ============================================================
# ШАГ 3: Выбор учебного заведения
# ============================================================

@router.callback_query(RegistrationStates.choosing_institution, F.data.startswith("inst:"))
async def process_institution(callback: CallbackQuery, state: FSMContext) -> None:
    """Обработка выбора конкретного учебного заведения."""
    try:
        institution_id = int(callback.data.split(":")[1])
        
        # Сохраняем ID заведения
        await state.update_data(institution_id=institution_id)
        
        # Переходим к выбору курса
        await callback.message.edit_text(
            "На каком ты курсе?",
            reply_markup=get_course_keyboard(max_course=6)
        )
        await state.set_state(RegistrationStates.choosing_course)
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка при выборе заведения: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


# ============================================================
# ШАГ 4: Выбор курса
# ============================================================

@router.callback_query(RegistrationStates.choosing_course, F.data.startswith("course:"))
async def process_course(callback: CallbackQuery, state: FSMContext) -> None:
    """Обработка выбора курса обучения."""
    try:
        course = int(callback.data.split(":")[1])
        
        # Сохраняем курс
        await state.update_data(course=course)
        
        # Переходим к выбору аватарки
        await callback.message.edit_text(
            "Последний шаг! Выбери себе аватарку 😎",
            reply_markup=get_avatar_keyboard()
        )
        await state.set_state(RegistrationStates.choosing_avatar)
        await callback.answer()
        
    except Exception as e:
        logger.error(f"Ошибка при выборе курса: {e}")
        await callback.answer("⚠️ Ошибка", show_alert=True)


# ============================================================
# ШАГ 5: Выбор аватарки и завершение регистрации
# ============================================================

@router.callback_query(RegistrationStates.choosing_avatar, F.data.startswith("avatar:"))
async def process_avatar(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    """
    Завершение регистрации: сохранение пользователя в БД
    и показ главного меню.
    """
    try:
        avatar_emoji = callback.data.split(":")[1]
        
        # Получаем все данные из FSM
        data = await state.get_data()
        
        # Создаём пользователя в БД
        new_user = User(
            tg_id=callback.from_user.id,
            name=data["name"],
            institution_id=data["institution_id"],
            course=data["course"],
            avatar_emoji=avatar_emoji,
        )
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        
        # Завершаем FSM
        await state.clear()
        
        # Получаем информацию о заведении для меню
        result = await session.execute(
            select(Institution).where(Institution.id == data["institution_id"])
        )
        institution = result.scalar_one_or_none()
        
        has_dormitory = bool(institution and institution.dormitory_address)
        has_chat = bool(institution and institution.chat_link)
        
        # Приветственное сообщение с главным меню
        await callback.message.edit_text(
            f"🎉 <b>Готово!</b>\n\n"
            f"{avatar_emoji} {data['name']}\n"
            f"📚 {institution.name if institution else 'Неизвестно'}\n"
            f"📅 {data['course']} курс\n\n"
            f"───────────────\n\n"
            f"Теперь выбери раздел:",
            reply_markup=get_main_menu_keyboard(
                has_dormitory=has_dormitory,
                has_chat=has_chat,
            ),
            parse_mode="HTML"
        )
        await callback.answer("Регистрация завершена! 🎉")
        
    except Exception as e:
        logger.error(f"Ошибка при завершении регистрации: {e}")
        await callback.answer("⚠️ Ошибка регистрации", show_alert=True)
