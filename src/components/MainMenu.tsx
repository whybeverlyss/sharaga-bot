/**
 * MainMenu.tsx — Главное меню Mini App.
 * Отображает разделы навигации в стиле Telegram.
 */

import { motion } from 'framer-motion';
import {
  ShoppingCart,
  UtensilsCrossed,
  Gamepad2,
  GraduationCap,
  Users,
  ChefHat,
  MessageCircle,
} from 'lucide-react';

interface MainMenuProps {
  userName: string;
  userEmoji: string;
  institutionName: string;
  course: number;
  onNavigate: (section: string) => void;
}

const menuItems = [
  { id: 'groceries', icon: ShoppingCart, label: 'Продуктовые рядом', emoji: '🛒', color: '#4CAF50' },
  { id: 'fastfood', icon: UtensilsCrossed, label: 'Фастфуд и шаверма', emoji: '🍔', color: '#FF9800' },
  { id: 'entertainment', icon: Gamepad2, label: 'Развлечения', emoji: '🎳', color: '#9C27B0' },
  { id: 'teachers', icon: GraduationCap, label: 'Педсостав', emoji: '👨‍🏫', color: '#2196F3' },
  { id: 'students', icon: Users, label: 'Студенты', emoji: '👥', color: '#00BCD4' },
  { id: 'recipes', icon: ChefHat, label: 'Рецепты для общаги', emoji: '🍳', color: '#FF5722' },
  { id: 'chat', icon: MessageCircle, label: 'Чат заведения', emoji: '💬', color: '#607D8B' },
];

export function MainMenu({ userName, userEmoji, institutionName, course, onNavigate }: MainMenuProps) {
  return (
    <div className="main-menu">
      {/* Профиль пользователя */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        className="main-menu__profile"
      >
        <div className="main-menu__avatar">{userEmoji}</div>
        <div className="main-menu__user-info">
          <h2 className="main-menu__name">{userName}</h2>
          <p className="main-menu__institution">
            {institutionName.split('—')[0].trim()} · {course} курс
          </p>
        </div>
      </motion.div>

      {/* Заголовок */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.1 }}
        className="main-menu__welcome"
      >
        <h1 className="main-menu__title">Шарага Бот</h1>
        <p className="main-menu__subtitle">Твой гид по студенческой жизни Липецка</p>
      </motion.div>

      {/* Сетка меню */}
      <div className="main-menu__grid">
        {menuItems.map((item, idx) => (
          <motion.button
            key={item.id}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.1 + idx * 0.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => onNavigate(item.id)}
            className="main-menu__item"
            style={{ '--item-color': item.color } as React.CSSProperties}
          >
            <span className="main-menu__item-emoji">{item.emoji}</span>
            <span className="main-menu__item-label">{item.label}</span>
          </motion.button>
        ))}
      </div>
    </div>
  );
}

export default MainMenu;
