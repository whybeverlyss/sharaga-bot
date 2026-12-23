/**
 * RecipeCard.tsx — Карточка рецепта для Telegram Mini App.
 * 
 * Отображает рецепт с ингредиентами, ценами, инструкцией.
 * Кнопка "Найти продукты рядом" открывает 2GIS.
 * Стиль: тёмная тема Telegram, адаптивность под мобильные.
 */

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ShoppingCart, ChefHat, Tag, ChevronDown, ChevronUp, MapPin } from 'lucide-react';
import { generate2GISLink, openStoreSearch } from '../utils/geolinks';
import type { RecipeCardData } from '../types';

interface RecipeCardProps {
  recipe: RecipeCardData;
  onBack?: () => void;
}

export function RecipeCard({ recipe, onBack }: RecipeCardProps) {
  const [showInstructions, setShowInstructions] = useState(false);

  // Координаты для 2GIS (из рецепта или дефолтные — ЛГТУ)
  const lat = recipe.coordinates?.lat ?? 52.6025;
  const lon = recipe.coordinates?.lon ?? 39.501267;
  const storeQuery = recipe.nearest_store_query ?? 'продуктовый магазин';

  // Обработчик кнопки "Найти продукты"
  const handleFindProducts = () => {
    openStoreSearch(lat, lon, storeQuery);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
      className="recipe-card"
    >
      {/* Заголовок рецепта */}
      <div className="recipe-card__header">
        <div className="recipe-card__icon">
          <ChefHat size={28} className="text-orange-400" />
        </div>
        <div className="recipe-card__title-area">
          <h2 className="recipe-card__title">{recipe.title}</h2>
          <div className="recipe-card__tags">
            {recipe.tags.map((tag, idx) => (
              <span key={idx} className="recipe-card__tag">
                <Tag size={10} className="inline mr-0.5" />
                {tag}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Блок стоимости */}
      <div className="recipe-card__price-block">
        <div className="recipe-card__price-item">
          <span className="recipe-card__price-label">Итого</span>
          <span className="recipe-card__price-value">{recipe.total_price}₽</span>
        </div>
        <div className="recipe-card__price-divider" />
        <div className="recipe-card__price-item">
          <span className="recipe-card__price-label">Порций</span>
          <span className="recipe-card__price-value">{recipe.portions_count}</span>
        </div>
        <div className="recipe-card__price-divider" />
        <div className="recipe-card__price-item">
          <span className="recipe-card__price-label">За порцию</span>
          <span className="recipe-card__price-value recipe-card__price-value--accent">
            {recipe.price_per_portion}₽
          </span>
        </div>
      </div>

      {/* Ингредиенты */}
      <div className="recipe-card__section">
        <h3 className="recipe-card__section-title">
          📝 Ингредиенты
        </h3>
        <ul className="recipe-card__ingredients">
          {recipe.ingredients.map((ing, idx) => (
            <motion.li
              key={idx}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.05 }}
              className="recipe-card__ingredient"
            >
              <span className="recipe-card__ingredient-name">
                {ing.name}
                <span className="recipe-card__ingredient-qty">({ing.quantity})</span>
              </span>
              <span className="recipe-card__ingredient-price">{ing.price}₽</span>
            </motion.li>
          ))}
        </ul>
      </div>

      {/* Инструкция (раскрывающаяся) */}
      <div className="recipe-card__section">
        <button
          onClick={() => setShowInstructions(!showInstructions)}
          className="recipe-card__section-toggle"
        >
          <h3 className="recipe-card__section-title">
            👨‍🍳 Приготовление
          </h3>
          {showInstructions ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
        </button>
        
        <AnimatePresence>
          {showInstructions && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: 'auto', opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.3 }}
              className="recipe-card__instructions"
            >
              <p>{recipe.instructions}</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Кнопка "Найти продукты рядом" */}
      <motion.button
        whileTap={{ scale: 0.97 }}
        onClick={handleFindProducts}
        className="recipe-card__cta"
      >
        <ShoppingCart size={20} />
        <span>🛒 Найти продукты рядом</span>
        <MapPin size={14} className="recipe-card__cta-pin" />
      </motion.button>

      {/* Кнопка назад */}
      {onBack && (
        <button onClick={onBack} className="recipe-card__back-btn">
          ← Назад к рецептам
        </button>
      )}
    </motion.div>
  );
}

export default RecipeCard;
