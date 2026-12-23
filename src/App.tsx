/**
 * App.tsx — Главный компонент Telegram Mini App "Шарага Бот".
 * 
 * Навигация: Главное меню → Рецепты (список) → Рецепт (карточка)
 * Использует Telegram WebApp API для интеграции с Telegram.
 */

import { useState, useEffect } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { MainMenu } from './components/MainMenu';
import { RecipeList } from './components/RecipeList';
import { RecipeCard } from './components/RecipeCard';
import { DEMO_RECIPES } from './data/recipes';
import type { RecipeCardData } from './types';

// Типы экранов приложения
type Screen = 'menu' | 'recipes' | 'recipe';

export default function App() {
  const [currentScreen, setCurrentScreen] = useState<Screen>('menu');
  const [selectedRecipe, setSelectedRecipe] = useState<RecipeCardData | null>(null);

  // Инициализация Telegram WebApp
  useEffect(() => {
    // Уведомляем Telegram, что Mini App готов
    if (window.Telegram?.WebApp) {
      window.Telegram.WebApp.ready();
      window.Telegram.WebApp.expand();
    }
  }, []);

  // Навигация по разделам
  const handleNavigate = (section: string) => {
    switch (section) {
      case 'recipes':
        setCurrentScreen('recipes');
        break;
      case 'groceries':
        // Открываем 2GIS напрямую
        if (window.Telegram?.WebApp) {
          window.Telegram.WebApp.openLink(
            'https://2gis.ru/lipetsk/search/%D0%BF%D1%80%D0%BE%D0%B4%D1%83%D0%BA%D1%82%D0%BE%D0%B2%D1%8B%D0%B9%20%D0%BC%D0%B0%D0%B3%D0%B0%D0%B7%D0%B8%D0%BD/pos/52.6025,39.501267'
          );
        }
        break;
      case 'fastfood':
        if (window.Telegram?.WebApp) {
          window.Telegram.WebApp.openLink(
            'https://2gis.ru/lipetsk/search/%D1%88%D0%B0%D0%B2%D0%B5%D1%80%D0%BC%D0%B0'
          );
        }
        break;
      default:
        // Для остальных разделов — заглушка
        break;
    }
  };

  // Выбор рецепта из списка
  const handleSelectRecipe = (recipe: RecipeCardData) => {
    setSelectedRecipe(recipe);
    setCurrentScreen('recipe');
  };

  // Возврат к списку рецептов
  const handleBackToList = () => {
    setSelectedRecipe(null);
    setCurrentScreen('recipes');
  };

  // Возврат в главное меню
  const handleBackToMenu = () => {
    setSelectedRecipe(null);
    setCurrentScreen('menu');
  };

  return (
    <div className="app-container">
      <AnimatePresence mode="wait">
        {currentScreen === 'menu' && (
          <motion.div
            key="menu"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.2 }}
          >
            <MainMenu
              userName="Студент"
              userEmoji="🧑‍🎓"
              institutionName="ЛГТУ — Липецкий государственный технический университет"
              course={2}
              onNavigate={handleNavigate}
            />
          </motion.div>
        )}

        {currentScreen === 'recipes' && (
          <motion.div
            key="recipes"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            transition={{ duration: 0.2 }}
          >
            <RecipeList
              recipes={DEMO_RECIPES}
              onSelect={handleSelectRecipe}
            />
            <button onClick={handleBackToMenu} className="back-button">
              ← Главное меню
            </button>
          </motion.div>
        )}

        {currentScreen === 'recipe' && selectedRecipe && (
          <motion.div
            key="recipe"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            transition={{ duration: 0.2 }}
          >
            <RecipeCard
              recipe={selectedRecipe}
              onBack={handleBackToList}
            />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
