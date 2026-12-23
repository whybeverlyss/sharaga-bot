"""
FSM-состояния для регистрации пользователя.
Определяет пошаговый процесс: имя → категория → заведение → курс → аватар.
"""

from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    """Состояния процесса регистрации нового пользователя."""
    
    # Ожидание ввода имени/никнейма
    waiting_for_name = State()
    
    # Выбор категории учебного заведения (ВУЗ / СПО)
    choosing_category = State()
    
    # Выбор конкретного учебного заведения
    choosing_institution = State()
    
    # Выбор курса обучения (1-6)
    choosing_course = State()
    
    # Выбор аватарки (эмодзи)
    choosing_avatar = State()


class RecipeStates(StatesGroup):
    """Состояния для раздела рецептов."""
    
    # Просмотр списка рецептов
    viewing_list = State()
    
    # Просмотр конкретного рецепта
    viewing_recipe = State()
