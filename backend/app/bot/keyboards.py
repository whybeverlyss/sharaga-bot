"""
Inline-клавиатуры для бота "Шарага Бот".
Содержит все клавиатуры для регистрации, меню и разделов.
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.database.models import Institution, InstitutionType


# ============================================================
# АВАТАРКИ (выбор эмодзи)
# ============================================================

AVATAR_OPTIONS = [
    ("🧑‍🎓", "Студент"),
    ("👩‍🎓", "Студентка"),
    ("🤓", "Ботан"),
    ("😎", "Крутой"),
    ("🧑‍💻", "Программист"),
    ("👨‍🔬", "Учёный"),
    ("🎨", "Творец"),
    ("🏋️", "Спортсмен"),
    ("📚", "Книжник"),
    ("🍕", "Гурман"),
]


def get_avatar_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора аватарки из эмодзи."""
    builder = InlineKeyboardBuilder()
    for emoji, label in AVATAR_OPTIONS:
        builder.button(text=f"{emoji} {label}", callback_data=f"avatar:{emoji}")
    builder.adjust(2)  # 2 кнопки в ряд
    return builder.as_markup()


# ============================================================
# РЕГИСТРАЦИЯ — ВЫБОР КАТЕГОРИИ
# ============================================================

def get_category_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора категории: ВУЗ или СПО."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🎓 Студент ВУЗа", callback_data="category:vuz")
    builder.button(text="📖 Студент СПО (колледж)", callback_data="category:spo")
    builder.adjust(1)
    return builder.as_markup()


# ============================================================
# РЕГИСТРАЦИЯ — ВЫБОР УЧЕБНОГО ЗАВЕДЕНИЯ
# ============================================================

def get_institution_keyboard(institutions: list[Institution]) -> InlineKeyboardMarkup:
    """
    Клавиатура выбора учебного заведения.
    Показывает только заведения выбранной категории.
    """
    builder = InlineKeyboardBuilder()
    for inst in institutions:
        # Сокращаем длинные названия для кнопок
        short_name = inst.name.split("—")[0].strip() if "—" in inst.name else inst.name[:30]
        builder.button(text=short_name, callback_data=f"inst:{inst.id}")
    builder.adjust(1)
    return builder.as_markup()


# ============================================================
# РЕГИСТРАЦИЯ — ВЫБОР КУРСА
# ============================================================

def get_course_keyboard(max_course: int = 6) -> InlineKeyboardMarkup:
    """Клавиатура выбора курса обучения."""
    builder = InlineKeyboardBuilder()
    for i in range(1, max_course + 1):
        builder.button(text=f"{i} курс", callback_data=f"course:{i}")
    builder.adjust(3)  # 3 кнопки в ряд
    return builder.as_markup()


# ============================================================
# ГЛАВНОЕ МЕНЮ
# ============================================================

def get_main_menu_keyboard(
    has_dormitory: bool = True,
    has_chat: bool = False,
) -> InlineKeyboardMarkup:
    """
    Главное меню бота.
    Динамически показывает кнопки в зависимости от наличия общаги и чата.
    """
    builder = InlineKeyboardBuilder()
    
    # Разделы, доступные всем
    builder.button(text="🛒 Продуктовые рядом", callback_data="menu:groceries")
    builder.button(text="🍔 Фастфуд и шаверма", callback_data="menu:fastfood")
    builder.button(text="🎳 Развлечения", callback_data="menu:entertainment")
    builder.button(text="👨‍🏫 Педсостав", callback_data="menu:teachers")
    builder.button(text="👥 Студенты", callback_data="menu:students")
    
    # Рецепты для общаги
    if has_dormitory:
        builder.button(text="🍳 Рецепты для общаги", callback_data="menu:recipes")
    
    # Чат заведения (если есть ссылка)
    if has_chat:
        builder.button(text="💬 Чат заведения", callback_data="menu:chat")
    
    builder.adjust(2)  # 2 кнопки в ряд
    return builder.as_markup()


# ============================================================
# РАЗДЕЛ РЕЦЕПТОВ
# ============================================================

def get_recipes_list_keyboard(recipes: list[dict]) -> InlineKeyboardMarkup:
    """Клавиатура со списком рецептов."""
    builder = InlineKeyboardBuilder()
    for recipe in recipes:
        builder.button(
            text=f"🍳 {recipe['title']} ({recipe['price_per_portion']}₽/порц)",
            callback_data=f"recipe:{recipe['id']}"
        )
    builder.button(text="⬅️ Назад в меню", callback_data="menu:back")
    builder.adjust(1)
    return builder.as_markup()


def get_recipe_detail_keyboard(recipe_id: int, has_coords: bool = True) -> InlineKeyboardMarkup:
    """Клавиатура для просмотра конкретного рецепта."""
    builder = InlineKeyboardBuilder()
    
    if has_coords:
        builder.button(
            text="🛒 Найти продукты рядом (2GIS)",
            callback_data=f"recipe:2gis:{recipe_id}"
        )
    
    builder.button(text="📋 Все рецепты", callback_data="menu:recipes")
    builder.button(text="⬅️ Главное меню", callback_data="menu:back")
    builder.adjust(1)
    return builder.as_markup()


# ============================================================
# НАВИГАЦИЯ
# ============================================================

def get_back_to_menu_keyboard() -> InlineKeyboardMarkup:
    """Кнопка возврата в главное меню."""
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Главное меню", callback_data="menu:back")
    return builder.as_markup()
