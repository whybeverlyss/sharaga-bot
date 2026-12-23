/**
 * Типы данных для приложения "Шарага Бот".
 */

/** Данные об ингредиенте рецепта */
export interface Ingredient {
  name: string;
  quantity: string;
  price: number;
}

/** Данные о рецепте */
export interface Recipe {
  id: number;
  title: string;
  ingredients: Ingredient[];
  instructions: string;
  image_url: string | null;
  total_price: number;
  portions_count: number;
  price_per_portion: number;
  tags: string[];
  institution_id: number | null;
  nearest_store_query: string;
  store_link: string | null;
}

/** Данные о пользователе */
export interface StudentUser {
  id: number;
  name: string;
  institution_id: number;
  course: number;
  avatar_emoji: string;
}

/** Данные об учебном заведении */
export interface Institution {
  id: number;
  name: string;
  type: 'vuz' | 'spo';
  dormitory_address: string | null;
  coordinates_lat: number | null;
  coordinates_lon: number | null;
  chat_link: string | null;
}

/** Данные для карточки рецепта (для статического отображения) */
export interface RecipeCardData {
  id: number;
  title: string;
  ingredients: Ingredient[];
  instructions: string;
  total_price: number;
  portions_count: number;
  price_per_portion: number;
  tags: string[];
  coordinates?: { lat: number; lon: number } | null;
  nearest_store_query?: string;
}
