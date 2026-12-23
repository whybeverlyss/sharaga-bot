/**
 * Демо-данные рецептов для статического отображения в Mini App.
 * В production данные приходят с backend API.
 */

import type { RecipeCardData } from '../types';

export const DEMO_RECIPES: RecipeCardData[] = [
  {
    id: 1,
    title: "Гречка по-студенчески с курицей",
    ingredients: [
      { name: "Гречка", quantity: "800 г", price: 85 },
      { name: "Куриные голени", quantity: "1 кг", price: 260 },
      { name: "Лук репчатый", quantity: "1 кг", price: 45 },
      { name: "Масло подсолнечное", quantity: "маленькая бутылка", price: 90 },
    ],
    instructions: "Обжарить лук до золотистости. Засыпать промытую гречку, залить водой (1:2). Тушить под крышкой 15 мин. В конце добавить курицу, специи, тушить ещё 20 мин.",
    total_price: 480,
    portions_count: 4,
    price_per_portion: 120,
    tags: ["#сытно", "#наужин"],
    coordinates: { lat: 52.6025, lon: 39.501267 },
    nearest_store_query: "продуктовый магазин",
  },
  {
    id: 2,
    title: "Доширак-Апгрейд (без плиты)",
    ingredients: [
      { name: "Лапша быстрого приготовления", quantity: "большая пачка", price: 65 },
      { name: "Яйца С1", quantity: "10 шт.", price: 120 },
      { name: "Сосиски бюджетные", quantity: "6 шт.", price: 160 },
      { name: "Сыр ломтиковый", quantity: "упаковка", price: 110 },
    ],
    instructions: "Заварить лапшу. Отдельно сварить яйцо и сосиску (или обжарить). Добавить в лапшу, сверху положить сыр.",
    total_price: 455,
    portions_count: 2,
    price_per_portion: 225,
    tags: ["#за5минут", "#безплиты"],
    coordinates: { lat: 52.6050, lon: 39.5960 },
    nearest_store_query: "продуктовый магазин",
  },
  {
    id: 3,
    title: "Студенческий плов из куриных голеней",
    ingredients: [
      { name: "Рис", quantity: "1 кг", price: 110 },
      { name: "Куриные голени", quantity: "1 кг", price: 260 },
      { name: "Морковь", quantity: "1 кг", price: 55 },
      { name: "Лук", quantity: "1 кг", price: 45 },
      { name: "Приправа для плова", quantity: "1 пакетик", price: 60 },
    ],
    instructions: "Обжарить лук и морковь до мягкости. Добавить нарезанные голени, обжарить 10 минут. Засыпать промытый рис, залить водой на 2 см выше риса. Добавить приправу, тушить под крышкой на медленном огне 25-30 минут.",
    total_price: 530,
    portions_count: 5,
    price_per_portion: 106,
    tags: ["#назавтрак", "#обед", "#ужин"],
    coordinates: { lat: 52.6025, lon: 39.501267 },
    nearest_store_query: "продуктовый магазин",
  },
];
