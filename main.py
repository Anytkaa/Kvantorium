# main.py
# Главный файл запуска приложения

import sys
import traceback
from tkinter import messagebox

from config import *
from utils import ensure_dir
from database import init_db
from views import RoleSelection

def main():
    """Основная функция запуска приложения"""
    try:
        print("=" * 50)
        print("Запуск системы 'Кванториум' версия 3.0")
        print("=" * 50)
        
        # Инициализируем базу данных
        if not init_db():
            messagebox.showerror("Ошибка", "Не удалось инициализировать базу данных")
            sys.exit(1)
        
        # Создаем папку для загрузок
        ensure_dir("uploads")
        
        print("\n✅ Система готова к работе!")
        print("📋 Учетные данные по умолчанию:")
        print("  👨‍💼 Администратор: admin / admin123")
        print("\n🚀 Запуск интерфейса...")
        
        # Запускаем окно выбора роли
        RoleSelection()
        
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        traceback.print_exc()
        messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()