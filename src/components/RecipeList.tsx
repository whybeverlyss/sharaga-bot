/**
 * RecipeList.tsx — Список рецептов с превью.
 * Показывает карточки рецептов с ценой за порцию.
 */

import { motion } from 'framer-motion';
import { ChefHat, Clock, Wallet } from 'lucide-react';
import type { RecipeCardData } from '../types';

interface RecipeListProps {
  recipes: RecipeCardData[];
  onSelect: (recipe: RecipeCardData) => void;
}

export function RecipeList({ recipes, onSelect }: RecipeListProps) {
  return (
    <div className="recipe-list">
      <div className="recipe-list__header">
        <h2 className="recipe-list__title">🍳 Рецепты для общаги</h2>
        <p className="recipe-list__subtitle">
          Бюджетные и простые блюда для студентов
        </p>
      </div>

      <div className="recipe-list__grid">
        {recipes.map((recipe, idx) => (
          <motion.button
            key={recipe.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.08 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => onSelect(recipe)}
            className="recipe-list__card"
          >
            <div className="recipe-list__card-icon">
              <ChefHat size={24} />
            </div>
            <div className="recipe-list__card-content">
              <h3 className="recipe-list__card-title">{recipe.title}</h3>
              <div className="recipe-list__card-meta">
                <span className="recipe-list__card-price">
                  <Wallet size={12} />
                  {recipe.price_per_portion}₽/порц
                </span>
                <span className="recipe-list__card-portions">
                  🍽 {recipe.portions_count} порц.
                </span>
              </div>
              <div className="recipe-list__card-tags">
                {recipe.tags.slice(0, 3).map((tag, i) => (
                  <span key={i} className="recipe-list__card-tag">{tag}</span>
                ))}
              </div>
            </div>
            <div className="recipe-list__card-arrow">→</div>
          </motion.button>
        ))}
      </div>
    </div>
  );
}

export default RecipeList;
