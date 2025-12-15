# views.py
# Основные классы окон интерфейса

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from datetime import datetime
import os
import random

from config import COLORS
from utils import center_window, make_root_window, ensure_dir
from database import *
from models import User, Project, Task, BoardItem

class RoleSelection:
    """Окно выбора роли"""
    def __init__(self):
        self.root = make_root_window("Кванториум — Выбор роли")
        self.root.configure(bg=COLORS['primary'])
        
        main_frame = tk.Frame(self.root, bg=COLORS['primary'])
        main_frame.pack(expand=True, fill='both', padx=50, pady=50)
        
        # Заголовок
        title_label = tk.Label(
            main_frame, 
            text="КВАНТОРИУМ", 
            font=("Arial", 28, "bold"), 
            bg=COLORS['primary'], 
            fg='white'
        )
        title_label.pack(pady=(0, 20))
        
        subtitle_label = tk.Label(
            main_frame, 
            text="Система управления проектами", 
            font=("Arial", 16), 
            bg=COLORS['primary'], 
            fg=COLORS['light']
        )
        subtitle_label.pack(pady=(0, 50))
        
        # Кнопки выбора роли
        button_frame = tk.Frame(main_frame, bg=COLORS['primary'])
        button_frame.pack()
        
        roles = [
            ("Администратор", 'admin', COLORS['danger']),
            ("Руководитель", 'teacher', COLORS['info']),
            ("Ученик", 'student', COLORS['success'])
        ]
        
        for role_text, role_type, color in roles:
            btn = tk.Button(
                button_frame, 
                text=role_text, 
                font=("Arial", 14, "bold"),
                bg=color, 
                fg='white',
                activebackground=color,
                activeforeground='white',
                relief='raised',
                width=20, 
                height=2,
                command=lambda rt=role_type: self.open_login(rt)
            )
            btn.pack(pady=10)
        
        # Кнопка выхода
        tk.Button(
            button_frame, 
            text="Выход", 
            font=("Arial", 12),
            bg=COLORS['dark'], 
            fg='white',
            command=self.root.quit
        ).pack(pady=20)
        
        center_window(self.root, 600, 500)
        self.root.mainloop()
    
    def open_login(self, role):
        """Открытие окна входа для выбранной роли"""
        self.root.destroy()
        LoginWindow(role)


class LoginWindow:
    """Окно входа в систему"""
    def __init__(self, role):
        self.role = role
        self.root = make_root_window(f"Вход ({role}) - Кванториум")
        
        main_frame = tk.Frame(self.root, bg=COLORS['background'])
        main_frame.pack(expand=True, fill='both', padx=50, pady=50)
        
        role_colors = {
            'admin': COLORS['danger'],
            'teacher': COLORS['info'],
            'student': COLORS['success']
        }
        role_color = role_colors.get(role, COLORS['primary'])
        
        # Заголовок
        header_frame = tk.Frame(main_frame, bg=role_color)
        header_frame.pack(fill='x', pady=(0, 30))
        
        role_label = tk.Label(
            header_frame, 
            text=f"ВХОД ({role.upper()})", 
            font=("Arial", 20, "bold"), 
            bg=role_color, 
            fg='white'
        )
        role_label.pack(pady=20)
        
        # Форма входа
        form_frame = tk.Frame(main_frame, bg=COLORS['background'])
        form_frame.pack()
        
        # Логин
        tk.Label(
            form_frame, 
            text="Логин:", 
            font=("Arial", 12), 
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))
        
        self.username = tk.Entry(form_frame, font=("Arial", 12), width=30)
        self.username.pack(pady=(0, 15))
        
        # Пароль
        tk.Label(
            form_frame, 
            text="Пароль:", 
            font=("Arial", 12), 
            bg=COLORS['background']
        ).pack(anchor='w', pady=(5, 5))
        
        self.password = tk.Entry(form_frame, show="*", font=("Arial", 12), width=30)
        self.password.pack(pady=(0, 20))
        
        # Кнопки
        buttons_frame = tk.Frame(form_frame, bg=COLORS['background'])
        buttons_frame.pack()
        
        login_btn = tk.Button(
            buttons_frame, 
            text="Войти", 
            font=("Arial", 12, "bold"),
            bg=role_color, 
            fg='white',
            command=self.login,
            width=15, 
            height=1
        )
        login_btn.pack(side='left', padx=5)
        
        back_btn = tk.Button(
            buttons_frame, 
            text="Назад", 
            font=("Arial", 11),
            bg=COLORS['dark'], 
            fg='white',
            command=self.go_back,
            width=15, 
            height=1
        )
        back_btn.pack(side='left', padx=5)
        
        self.username.focus()
        center_window(self.root, 500, 400)
        self.root.mainloop()
    
    def login(self):
        """Обработка входа"""
        login = self.username.get()
        password = self.password.get()
        
        if not login or not password:
            messagebox.showwarning("Ошибка", "Введите логин и пароль")
            return
        
        auth = authenticate(login, password)
        if auth and auth['role'] == self.role:
            self.root.destroy()
            # Создаем объект пользователя
            user = User(id=auth['id'], login=auth['login'], 
                       full_name=auth['full_name'], role=auth['role'])
            
            # Запуск соответствующего окна
            if self.role == 'admin':
                from admin_views import AdminWindow
                AdminWindow(user)
            elif self.role == 'teacher':
                from teacher_views import TeacherWindow
                TeacherWindow(user)
            elif self.role == 'student':
                from student_views import StudentWindow
                StudentWindow(user)
        else:
            messagebox.showerror("Ошибка", "Неверный логин, пароль или роль не совпадает.")
    
    def go_back(self):
        """Возврат к выбору роли"""
        self.root.destroy()
        RoleSelection()


class BaseWindow:
    """Базовый класс окна"""
    def __init__(self, user, title):
        self.user = user
        self.root = make_root_window(title)
        self.setup_menu()
        self.setup_notebook()
        
    def setup_menu(self):
        """Настройка меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)
    
    def setup_notebook(self):
        """Настройка вкладок"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
    
    def show_about(self):
        """Показать информацию о программе"""
        messagebox.showinfo(
            "О программе", 
            f"Кванториум - Система управления проектами\nВерсия 3.0\n\n"
            f"Пользователь: {self.user.full_name}\n"
            f"Роль: {self.user.role}"
        )