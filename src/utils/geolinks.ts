/**
 * Утилита для генерации ссылок на 2GIS.
 * Используется для открытия карты с поиском магазинов рядом с общежитием.
 */

/**
 * Генерирует ссылку на 2GIS с указанной локацией и поисковым запросом.
 * 
 * @param lat - Широта центра поиска
 * @param lon - Долгота центра поиска
 * @param query - Поисковый запрос (например, "продуктовый магазин")
 * @param zoom - Уровень масштабирования карты (1-19)
 * @returns URL-строка для открытия в браузере
 * 
 * @example
 * generate2GISLink(52.6025, 39.501267, "Чижик")
 * // => "https://2gis.ru/lipetsk/search/Чижик/pos/52.6025,39.501267"
 */
export function generate2GISLink(
  lat: number,
  lon: number,
  query: string = "продуктовый магазин",
  zoom: number = 16
): string {
  const encodedQuery = encodeURIComponent(query);
  return `https://2gis.ru/lipetsk/search/${encodedQuery}/pos/${lat},${lon}?m=${lon},${lat},${zoom}`;
}

/**
 * Генерирует ссылку на маршрут в 2GIS (от точки А до точки Б).
 */
export function generate2GISDirectionsLink(
  fromLat: number,
  fromLon: number,
  toLat: number,
  toLon: number
): string {
  return `https://2gis.ru/lipetsk/directions?from=${fromLon},${fromLat}&to=${toLon},${toLat}`;
}

/**
 * Координаты общежитий основных заведений Липецка.
 */
export const DORMITORY_COORDINATES: Record<string, { lat: number; lon: number; address: string }> = {
  'ЛГТУ': { lat: 52.6025, lon: 39.501267, address: 'ул. Московская, 30' },
  'ЛГПУ': { lat: 52.6050, lon: 39.5960, address: 'ул. Салтыкова-Щедрина, 154' },
};

/**
 * Открывает 2GIS в браузере с поиском магазинов рядом.
 * Использует Telegram WebApp API для открытия ссылки.
 */
export function openStoreSearch(
  lat: number,
  lon: number,
  query: string = "продуктовый магазин"
): void {
  const url = generate2GISLink(lat, lon, query);
  
  // Если доступен Telegram WebApp — открываем через него
  if (window.Telegram?.WebApp) {
    window.Telegram.WebApp.openLink(url);
  } else {
    // Fallback: открываем в новом окне
    window.open(url, '_blank');
  }
}

// Расширение для TypeScript — типизация Telegram WebApp
declare global {
  interface Window {
    Telegram?: {
      WebApp?: {
        openLink: (url: string) => void;
        close: () => void;
        ready: () => void;
        expand: () => void;
        themeParams: Record<string, string>;
        colorScheme: 'light' | 'dark';
      };
    };
  }
}
