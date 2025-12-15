# config.py
# Настройки системы

# Настройки БД
DB_NAME = "kvantorium1_db"
DB_USER = "postgres"
DB_PASSWORD = "12345"  # Измените на ваш пароль!
DB_HOST = "localhost"
DB_PORT = "5432"

# Современная цветовая схема с градиентами
COLORS = {
    'primary': '#4A6FA5',       # Основной синий
    'secondary': '#166088',     # Темно-синий
    'accent': '#17BEBB',        # Бирюзовый акцент
    'success': '#4CAF50',       # Зеленый успех
    'warning': '#FF9800',       # Оранжевый предупреждение
    'danger': '#F44336',        # Красный опасность
    'info': '#2196F3',          # Голубой информация
    'light': '#F8F9FA',         # Светлый фон
    'dark': '#343A40',          # Темный текст
    'background': '#FFFFFF',    # Белый фон
    'gradient_start': '#667eea', # Начало градиента
    'gradient_end': '#764ba2',   # Конец градиента
    'card_bg': '#FFFFFF',       # Фон карточек
    'card_shadow': '#E3E6E8',   # Тень карточек
    'text_primary': '#2C3E50',  # Основной текст
    'text_secondary': '#7F8C8D',# Вторичный текст
    'hover': '#F5F7FA',         # Цвет при наведении
    'border': '#E1E8ED',        # Цвет границ
}

# Анимации
ANIMATION_SPEED = 150  # мс для анимаций
HOVER_EFFECT = True    # Включить эффекты наведения

# Пути
UPLOAD_DIR = "uploads"