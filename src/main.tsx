/**
 * main.tsx — Точка входа Telegram Mini App "Шарага Бот".
 * Инициализирует React-приложение и Telegram WebApp SDK.
 */

import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

// Инициализация Telegram WebApp
const initTelegramApp = () => {
  if (window.Telegram?.WebApp) {
    const tg = window.Telegram.WebApp;
    
    // Готовим Mini App
    tg.ready();
    
    // Разворачиваем на весь экран
    tg.expand();
    
    // Устанавливаем цвет header (если доступно)
    (tg as any).setHeaderColor?.('#1a1a2e');
    
    // Устанавливаем цвет фона (если доступно)
    (tg as any).setBackgroundColor?.('#1a1a2e');
    
    console.log('🤖 Telegram WebApp initialized');
    console.log(`📱 Color scheme: ${tg.colorScheme}`);
  }
};

// Запускаем инициализацию
initTelegramApp();

// Рендерим приложение
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
