"""
API-роуты для Telegram Mini App.
Предоставляет данные для фронтенда: рецепты, заведения, пользователи.
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.database.models import Institution, User, Recipe, InstitutionType
from app.utils.geolinks import generate_2gis_link

logger = logging.getLogger(__name__)
router = APIRouter()


# ============================================================
# Pydantic-схемы для ответов API
# ============================================================

class InstitutionResponse(BaseModel):
    """Схема ответа с данными о заведении."""
    id: int
    name: str
    type: str
    dormitory_address: Optional[str] = None
    coordinates_lat: Optional[float] = None
    coordinates_lon: Optional[float] = None
    chat_link: Optional[str] = None

    class Config:
        from_attributes = True


class IngredientResponse(BaseModel):
    """Схема ингредиента."""
    name: str
    quantity: str
    price: int


class RecipeResponse(BaseModel):
    """Схема ответа с данными о рецепте."""
    id: int
    title: str
    ingredients: list[IngredientResponse]
    instructions: str
    image_url: Optional[str] = None
    total_price: int
    portions_count: int
    price_per_portion: int
    tags: list[str]
    institution_id: Optional[int] = None
    nearest_store_query: str
    store_link: Optional[str] = None

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    """Схема ответа с данными о пользователе."""
    id: int
    name: str
    institution_id: int
    course: int
    avatar_emoji: str

    class Config:
        from_attributes = True


class StoreLinkResponse(BaseModel):
    """Схема ответа со ссылкой на 2GIS."""
    url: str
    query: str
    lat: float
    lon: float


# ============================================================
# РОУТЫ: Учебные заведения
# ============================================================

@router.get("/institutions", response_model=list[InstitutionResponse])
async def get_institutions(
    type: Optional[str] = Query(None, description="Фильтр по типу: vuz или spo"),
    session: AsyncSession = Depends(get_session),
):
    """Получить список всех учебных заведений."""
    try:
        query = select(Institution)
        
        if type:
            inst_type = InstitutionType.VUZ if type == "vuz" else InstitutionType.SPO
            query = query.where(Institution.type == inst_type)
        
        result = await session.execute(query.order_by(Institution.name))
        institutions = result.scalars().all()
        
        return institutions
        
    except Exception as e:
        logger.error(f"Ошибка получения заведений: {e}")
        raise HTTPException(status_code=500, detail="Ошибка сервера")


@router.get("/institutions/{institution_id}", response_model=InstitutionResponse)
async def get_institution(
    institution_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Получить данные о конкретном заведении."""
    result = await session.execute(
        select(Institution).where(Institution.id == institution_id)
    )
    institution = result.scalar_one_or_none()
    
    if not institution:
        raise HTTPException(status_code=404, detail="Заведение не найдено")
    
    return institution


# ============================================================
# РОУТЫ: Рецепты
# ============================================================

@router.get("/recipes", response_model=list[RecipeResponse])
async def get_recipes(
    institution_id: Optional[int] = Query(None, description="Фильтр по заведению"),
    session: AsyncSession = Depends(get_session),
):
    """Получить список рецептов с расчётом стоимости."""
    try:
        query = select(Recipe).order_by(Recipe.price_per_portion)
        
        if institution_id:
            query = query.where(Recipe.institution_id == institution_id)
        
        result = await session.execute(query)
        recipes = result.scalars().all()
        
        # Формируем ответ с ссылками на 2GIS
        response = []
        for recipe in recipes:
            store_link = None
            if recipe.institution and recipe.institution.coordinates_lat:
                store_link = generate_2gis_link(
                    lat=recipe.institution.coordinates_lat,
                    lon=recipe.institution.coordinates_lon,
                    query=recipe.nearest_store_query,
                )
            
            response.append(RecipeResponse(
                id=recipe.id,
                title=recipe.title,
                ingredients=[IngredientResponse(**ing) for ing in recipe.ingredients_json],
                instructions=recipe.instructions,
                image_url=recipe.image_url,
                total_price=recipe.total_price,
                portions_count=recipe.portions_count,
                price_per_portion=recipe.price_per_portion,
                tags=recipe.tags_json or [],
                institution_id=recipe.institution_id,
                nearest_store_query=recipe.nearest_store_query,
                store_link=store_link,
            ))
        
        return response
        
    except Exception as e:
        logger.error(f"Ошибка получения рецептов: {e}")
        raise HTTPException(status_code=500, detail="Ошибка сервера")


@router.get("/recipes/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(
    recipe_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Получить данные конкретного рецепта."""
    result = await session.execute(
        select(Recipe).where(Recipe.id == recipe_id)
    )
    recipe = result.scalar_one_or_none()
    
    if not recipe:
        raise HTTPException(status_code=404, detail="Рецепт не найден")
    
    store_link = None
    if recipe.institution and recipe.institution.coordinates_lat:
        store_link = generate_2gis_link(
            lat=recipe.institution.coordinates_lat,
            lon=recipe.institution.coordinates_lon,
            query=recipe.nearest_store_query,
        )
    
    return RecipeResponse(
        id=recipe.id,
        title=recipe.title,
        ingredients=[IngredientResponse(**ing) for ing in recipe.ingredients_json],
        instructions=recipe.instructions,
        image_url=recipe.image_url,
        total_price=recipe.total_price,
        portions_count=recipe.portions_count,
        price_per_portion=recipe.price_per_portion,
        tags=recipe.tags_json or [],
        institution_id=recipe.institution_id,
        nearest_store_query=recipe.nearest_store_query,
        store_link=store_link,
    )


# ============================================================
# РОУТЫ: Пользователи
# ============================================================

@router.get("/users/classmates", response_model=list[UserResponse])
async def get_classmates(
    tg_id: int = Query(..., description="Telegram ID пользователя"),
    session: AsyncSession = Depends(get_session),
):
    """Получить список однокашников пользователя."""
    try:
        # Находим пользователя
        user_result = await session.execute(
            select(User).where(User.tg_id == tg_id)
        )
        user = user_result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        
        # Получаем однокашников
        result = await session.execute(
            select(User).where(
                User.institution_id == user.institution_id,
                User.tg_id != tg_id,
            ).order_by(User.course)
        )
        classmates = result.scalars().all()
        
        return classmates
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения однокашников: {e}")
        raise HTTPException(status_code=500, detail="Ошибка сервера")


# ============================================================
# РОУТЫ: 2GIS ссылки
# ============================================================

@router.get("/store-link", response_model=StoreLinkResponse)
async def get_store_link(
    institution_id: int = Query(..., description="ID учебного заведения"),
    query: str = Query("продуктовый магазин", description="Поисковый запрос"),
    session: AsyncSession = Depends(get_session),
):
    """Генерирует ссылку на 2GIS для поиска магазинов рядом."""
    result = await session.execute(
        select(Institution).where(Institution.id == institution_id)
    )
    institution = result.scalar_one_or_none()
    
    if not institution:
        raise HTTPException(status_code=404, detail="Заведение не найдено")
    
    lat = institution.coordinates_lat or 52.6025
    lon = institution.coordinates_lon or 39.501267
    
    url = generate_2gis_link(lat=lat, lon=lon, query=query)
    
    return StoreLinkResponse(url=url, query=query, lat=lat, lon=lon)
