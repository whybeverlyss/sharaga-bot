"""
Утилита для генерации ссылок на 2GIS.
Позволяет открывать карту с поиском магазинов рядом с общежитием.
"""

from urllib.parse import quote


def generate_2gis_link(
    lat: float,
    lon: float,
    query: str = "продуктовый магазин",
    zoom: int = 16,
) -> str:
    """
    Генерирует ссылку на 2GIS с указанной локацией и поисковым запросом.
    
    Args:
        lat: Широта центра поиска
        lon: Долгота центра поиска
        query: Поисковый запрос (например, "продуктовый магазин")
        zoom: Уровень масштабирования карты (1-19)
    
    Returns:
        URL-строка для открытия в браузере
    
    Example:
        >>> generate_2gis_link(52.6025, 39.501267, "Чижик")
        'https://2gis.ru/lipetsk/search/Чижик/pos/52.6025,39.501267'
    """
    encoded_query = quote(query)
    # Формат ссылки 2GIS: /city/search/query/pos/lat,lon
    url = (
        f"https://2gis.ru/lipetsk/search/{encoded_query}"
        f"/pos/{lat},{lon}"
        f"?m={lon},{lat},{zoom}"
    )
    return url


def generate_2gis_directions_link(
    from_lat: float,
    from_lon: float,
    to_lat: float,
    to_lon: float,
) -> str:
    """
    Генерирует ссылку на маршрут в 2GIS (от точки А до точки Б).
    
    Args:
        from_lat: Широта начальной точки
        from_lon: Долгота начальной точки
        to_lat: Широта конечной точки
        to_lon: Долгота конечной точки
    
    Returns:
        URL-строка для построения маршрута
    """
    url = (
        f"https://2gis.ru/lipetsk/directions"
        f"?from={from_lon},{from_lat}"
        f"&to={to_lon},{to_lat}"
    )
    return url


def generate_2gis_place_link(
    lat: float,
    lon: float,
    name: str = "",
) -> str:
    """
    Генерирует ссылку на конкретное место в 2GIS.
    
    Args:
        lat: Широта места
        lon: Долгота места
        name: Название места (опционально)
    
    Returns:
        URL-строка для открытия места на карте
    """
    url = f"https://2gis.ru/lipetsk/geo/{lon},{lat}"
    return url


# ============================================================
# Координаты общежитий для быстрого доступа
# ============================================================

DORMITORY_COORDINATES = {
    "ЛГТУ": {"lat": 52.6025, "lon": 39.501267, "address": "ул. Московская, 30"},
    "ЛГПУ": {"lat": 52.6050, "lon": 39.5960, "address": "ул. Салтыкова-Щедрина, 154"},
}


def get_store_search_url(institution_key: str, store_type: str = "продуктовый магазин") -> str:
    """
    Быстрая функция для получения ссылки на поиск магазинов рядом с общежитием.
    
    Args:
        institution_key: Ключ заведения (например, "ЛГТУ")
        store_type: Тип магазина для поиска
    
    Returns:
        URL для 2GIS или строку-заглушку, если заведение не найдено
    """
    coords = DORMITORY_COORDINATES.get(institution_key)
    if not coords:
        return f"https://2gis.ru/lipetsk/search/{quote(store_type)}"
    
    return generate_2gis_link(
        lat=coords["lat"],
        lon=coords["lon"],
        query=store_type,
    )
