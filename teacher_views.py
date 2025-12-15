# teacher_views.py
# Классы окон руководителя

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import os
import random

from config import COLORS
from database import *
from models import User, Project, Task, BoardItem
from views import BaseWindow


class TeacherWindow(BaseWindow):
    """Окно руководителя"""
    def __init__(self, user):
        super().__init__(user, f"Руководитель — {user.full_name}")
        
        # Вкладки
        self.tab_projects = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_tasks = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_team = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_board = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_achievements = tk.Frame(self.notebook, bg=COLORS['background'])
        
        self.notebook.add(self.tab_projects, text="Мои проекты")
        self.notebook.add(self.tab_tasks, text="Задачи")
        self.notebook.add(self.tab_team, text="Команда")
        self.notebook.add(self.tab_board, text="Доска")
        self.notebook.add(self.tab_achievements, text="Достижения")
        
        self.setup_projects_tab()
        self.setup_tasks_tab()
        self.setup_team_tab()
        self.setup_board_tab()
        self.setup_achievements_tab()
        
        self.root.mainloop()
    
    def setup_projects_tab(self):
        """Настройка вкладки проектов"""
        control_frame = tk.Frame(self.tab_projects, bg=COLORS['light'])
        control_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(
            control_frame, 
            text="Создать проект", 
            bg=COLORS['success'], 
            fg='white',
            command=self.create_project_dialog
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Обновить", 
            bg=COLORS['info'], 
            fg='white',
            command=self.load_teacher_projects
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Показать задачи", 
            bg=COLORS['accent'], 
            fg='white',
            command=self.show_project_tasks_teacher
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Добавить ученика", 
            bg=COLORS['warning'], 
            fg='white',
            command=self.add_student_to_system
        ).pack(side='left', padx=5)
        
        # Список проектов
        self.teacher_projects_list = tk.Listbox(self.tab_projects, font=("Arial", 11), height=15)
        self.teacher_projects_list.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        scrollbar = tk.Scrollbar(self.teacher_projects_list)
        scrollbar.pack(side='right', fill='y')
        
        self.teacher_projects_list.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.teacher_projects_list.yview)
        
        self.load_teacher_projects()
    
    def load_teacher_projects(self):
        """Загрузка проектов руководителя"""
        self.teacher_projects_list.delete(0, tk.END)
        projects_data = list_projects(self.user.id, 'teacher')
        
        if not projects_data:
            self.teacher_projects_list.insert(tk.END, "У вас пока нет проектов")
            return
            
        for project_data in projects_data:
            project_id, name, description, teacher_name = project_data
            self.teacher_projects_list.insert(tk.END, f"{project_id}. {name} (Руководитель: {teacher_name or 'Вы'})")
    
    def get_selected_project_id(self):
        """Получение ID выбранного проекта"""
        selection = self.teacher_projects_list.curselection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите проект")
            return None
        
        project_text = self.teacher_projects_list.get(selection[0])
        if "." in project_text:
            return int(project_text.split('.')[0])
        return None
    
    def create_project_dialog(self):
        """Диалог создания проекта руководителем с добавлением учеников"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Создать проект")
        dialog.geometry("600x600")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Центрирование окна
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Название проекта
        tk.Label(main_frame, text="Название проекта:", bg=COLORS['background'], 
                font=("Arial", 11, "bold")).pack(anchor='w', pady=(0, 5))
        name_entry = tk.Entry(main_frame, width=50, font=("Arial", 11))
        name_entry.pack(pady=(0, 15), fill='x')
        
        # Описание
        tk.Label(main_frame, text="Описание:", bg=COLORS['background'], 
                font=("Arial", 11, "bold")).pack(anchor='w', pady=(0, 5))
        
        desc_frame = tk.Frame(main_frame, bg=COLORS['background'])
        desc_frame.pack(fill='x', pady=(0, 15))
        
        desc_text = tk.Text(desc_frame, height=5, width=50, font=("Arial", 10))
        desc_text.pack(side='left', fill='both', expand=True)
        
        desc_scrollbar = tk.Scrollbar(desc_frame, command=desc_text.yview)
        desc_scrollbar.pack(side='right', fill='y')
        desc_text.config(yscrollcommand=desc_scrollbar.set)
        
        # Выбор учеников для проекта
        tk.Label(main_frame, text="Выберите учеников для проекта:", bg=COLORS['background'], 
                font=("Arial", 11, "bold")).pack(anchor='w', pady=(0, 5))
        
        students_frame = tk.LabelFrame(main_frame, text="Список учеников", bg=COLORS['light'])
        students_frame.pack(fill='both', expand=True, pady=(0, 15))
        
        # Фрейм для списка учеников с прокруткой
        list_frame = tk.Frame(students_frame, bg=COLORS['light'])
        list_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.teacher_project_students_listbox = tk.Listbox(
            list_frame, 
            selectmode='multiple', 
            font=("Arial", 10),
            bg='white'
        )
        self.teacher_project_students_listbox.pack(side='left', fill='both', expand=True)
        
        list_scrollbar = tk.Scrollbar(list_frame, command=self.teacher_project_students_listbox.yview)
        list_scrollbar.pack(side='right', fill='y')
        self.teacher_project_students_listbox.config(yscrollcommand=list_scrollbar.set)
        
        # Заполняем список учеников
        students = get_all_users_by_role('student')
        if not students:
            self.teacher_project_students_listbox.insert(tk.END, "Нет доступных учеников в системе")
            self.teacher_project_students_listbox.config(state='disabled')
        else:
            for student in students:
                student_id, full_name, login = student[:3]
                self.teacher_project_students_listbox.insert(tk.END, f"{student_id}. {full_name} ({login})")
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg=COLORS['background'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        def save_project():
            name = name_entry.get().strip()
            description = desc_text.get("1.0", tk.END).strip()
            
            if not name:
                messagebox.showwarning("Внимание", "Введите название проекта")
                return
            
            try:
                # Создаем проект
                project_id = create_project(name, description, self.user.id)
                
                # Добавляем выбранных учеников в команду
                selected_indices = self.teacher_project_students_listbox.curselection()
                if selected_indices and students:  # Проверяем, что есть ученики и выбраны
                    team_id = get_team_id_by_project(project_id)
                    if team_id:
                        for index in selected_indices:
                            student_text = self.teacher_project_students_listbox.get(index)
                            try:
                                student_id = int(student_text.split('.')[0])
                                add_user_to_team(team_id, student_id)
                            except:
                                continue  # Пропускаем некорректные записи
                
                messagebox.showinfo("Успех", f"Проект '{name}' успешно создан!")
                dialog.destroy()
                self.load_teacher_projects()
                self.load_team_projects()
                self.load_teacher_board_projects()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать проект: {str(e)}")
        
        tk.Button(button_frame, text="Создать проект", bg=COLORS['success'], fg='white',
                 command=save_project, font=("Arial", 11)).pack(side='left', padx=20, pady=10)
        
        tk.Button(button_frame, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy, font=("Arial", 11)).pack(side='right', padx=20, pady=10)
        
        name_entry.focus_set()
    
    def add_student_to_system(self):
        """Добавление нового ученика в систему"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить ученика")
        dialog.geometry("400x350")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Центрирование
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="ФИО ученика:", bg=COLORS['background'], 
                font=("Arial", 11)).pack(anchor='w', pady=(0, 5))
        name_entry = tk.Entry(main_frame, width=40, font=("Arial", 11))
        name_entry.pack(pady=(0, 15), fill='x')
        
        tk.Label(main_frame, text="Логин:", bg=COLORS['background'], 
                font=("Arial", 11)).pack(anchor='w', pady=(0, 5))
        login_entry = tk.Entry(main_frame, width=40, font=("Arial", 11))
        login_entry.pack(pady=(0, 15), fill='x')
        
        tk.Label(main_frame, text="Пароль:", bg=COLORS['background'], 
                font=("Arial", 11)).pack(anchor='w', pady=(0, 5))
        pass_entry = tk.Entry(main_frame, width=40, font=("Arial", 11), show="*")
        pass_entry.pack(pady=(0, 20), fill='x')
        
        def save_student():
            full_name = name_entry.get().strip()
            login = login_entry.get().strip()
            password = pass_entry.get().strip()
            
            if not all([full_name, login, password]):
                messagebox.showwarning("Внимание", "Заполните все поля")
                return
            
            if len(password) < 4:
                messagebox.showwarning("Внимание", "Пароль должен содержать минимум 4 символа")
                return
            
            try:
                create_user(login, password, full_name, 'student')
                messagebox.showinfo("Успех", "Ученик успешно добавлен в систему")
                dialog.destroy()
                
                # Обновляем списки учеников
                self.refresh_student_lists()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить ученика: {str(e)}")
        
        button_frame = tk.Frame(main_frame, bg=COLORS['background'])
        button_frame.pack(fill='x', pady=(10, 0))
        
        tk.Button(button_frame, text="Сохранить", bg=COLORS['success'], fg='white',
                 command=save_student, font=("Arial", 11)).pack(side='left', padx=20, pady=10)
        
        tk.Button(button_frame, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy, font=("Arial", 11)).pack(side='right', padx=20, pady=10)
        
        name_entry.focus_set()
    
    def refresh_student_lists(self):
        """Обновление списков учеников во всех комбобоксах"""
        # Обновляем в диалоге создания проекта
        if hasattr(self, 'teacher_project_students_listbox'):
            try:
                self.teacher_project_students_listbox.delete(0, tk.END)
                students = get_all_users_by_role('student')
                if students:
                    for student in students:
                        student_id, full_name, login = student[:3]
                        self.teacher_project_students_listbox.insert(tk.END, f"{student_id}. {full_name} ({login})")
                else:
                    self.teacher_project_students_listbox.insert(tk.END, "Нет доступных учеников в системе")
            except:
                pass
    
    def show_project_tasks_teacher(self):
        """Показать задачи проекта в виде канбан-доски (полноэкранной)"""
        project_id = self.get_selected_project_id()
        if not project_id:
            return
        
        # Получаем данные проекта
        conn = connect_db()
        cur = conn.cursor()
        try:
            cur.execute("SELECT name FROM projects WHERE id = %s", (project_id,))
            project = cur.fetchone()
            if not project:
                messagebox.showerror("Ошибка", "Проект не найден")
                return
            project_name = project[0]
        finally:
            cur.close()
            conn.close()
        
        # Создаем полноэкранное окно канбан-доски
        kanban_window = tk.Toplevel(self.root)
        kanban_window.title(f"Канбан-доска проекта: {project_name}")
        kanban_window.state('zoomed')  # Полноэкранный режим
        kanban_window.configure(bg=COLORS['background'])
        
        # Заголовок
        header_frame = tk.Frame(kanban_window, bg=COLORS['primary'])
        header_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(header_frame, text=f"Канбан-доска проекта: {project_name}", 
                font=("Arial", 18, "bold"), bg=COLORS['primary'], fg='white').pack(pady=15)
        
        # Фрейм для колонок
        columns_frame = tk.Frame(kanban_window, bg=COLORS['background'])
        columns_frame.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Определяем колонки для канбан-доски
        status_columns = [
            ('new', 'Новые', COLORS['info']),
            ('in_progress', 'В работе', COLORS['warning']),
            ('rework', 'На доработке', COLORS['danger']),
            ('done', 'Выполнено', COLORS['success'])
        ]
        
        # Создаем колонки - более узкие для полноэкранного режима
        self.kanban_columns = {}
        self.kanban_tasks = {}  # Словарь для хранения виджетов задач
        
        for i, (status, title, color) in enumerate(status_columns):
            # Фрейм колонки - делаем уже
            column_frame = tk.Frame(columns_frame, bg=COLORS['light'], relief='ridge', borderwidth=2)
            column_frame.pack(side='left', fill='both', expand=True, padx=5, ipadx=5)
            
            # Заголовок колонки
            tk.Label(column_frame, text=title, bg=color, fg='white', 
                    font=("Arial", 14, "bold")).pack(fill='x', pady=(5, 10), ipady=5)
            
            # Canvas для задач с прокруткой
            canvas = tk.Canvas(column_frame, bg=COLORS['light'], highlightthickness=0)
            scrollbar = tk.Scrollbar(column_frame, orient='vertical', command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=COLORS['light'])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e, c=canvas: c.configure(scrollregion=c.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
            
            self.kanban_columns[status] = scrollable_frame
        
        def load_kanban_tasks():
            """Загрузка задач в канбан-доску"""
            # Очищаем все колонки
            for column_frame in self.kanban_columns.values():
                for widget in column_frame.winfo_children():
                    widget.destroy()
            
            # Очищаем словарь задач
            self.kanban_tasks.clear()
            
            # Получаем задачи проекта
            tasks = list_tasks(project_id=project_id)
            
            # Группируем задачи по статусам
            tasks_by_status = {}
            for task in tasks:
                task_id, title, description, status, due_date, executor_id, proj_id, project_name, executor_name = task
                if status not in tasks_by_status:
                    tasks_by_status[status] = []
                tasks_by_status[status].append(task)
            
            # Отображаем задачи в соответствующих колонках
            for status, column_frame in self.kanban_columns.items():
                if status in tasks_by_status:
                    for task in tasks_by_status[status]:
                        task_id, title, description, status_val, due_date, executor_id, proj_id, project_name, executor_name = task
                        
                        # Создаем карточку задачи - компактнее для узких колонок
                        card_frame = tk.Frame(column_frame, bg='white', relief='ridge', borderwidth=1)
                        card_frame.pack(fill='x', padx=3, pady=3, ipadx=3, ipady=3)
                        
                        # Сохраняем ссылку на карточку
                        self.kanban_tasks[task_id] = {
                            'frame': card_frame,
                            'status': status_val,
                            'task_id': task_id,
                            'column': column_frame
                        }
                        
                        # Заголовок задачи (короткий, чтобы помещался)
                        short_title = title[:30] + "..." if len(title) > 30 else title
                        tk.Label(card_frame, text=short_title, bg='white', 
                                font=("Arial", 9, "bold"), wraplength=150, justify='left').pack(anchor='w', padx=3, pady=(2, 0))
                        
                        # Исполнитель (только если есть)
                        if executor_name:
                            tk.Label(card_frame, text=f"👤 {executor_name[:15]}", 
                                    bg='white', font=("Arial", 7), fg='#555').pack(anchor='w', padx=3)
                        
                        # Срок выполнения (только если есть)
                        if due_date:
                            tk.Label(card_frame, text=f"📅 {due_date}", 
                                    bg='white', font=("Arial", 7), fg='#555').pack(anchor='w', padx=3)
                        
                        # Кнопка просмотра деталей (маленькая)
                        tk.Button(card_frame, text="Подробнее", 
                                command=lambda tid=task_id: self.show_task_details_teacher(tid),
                                bg=COLORS['info'], fg='white', font=("Arial", 7)).pack(pady=2)
                        
                        # Добавляем возможность перетаскивания ВСЕХ задач (руководитель может все)
                        card_frame.bind("<Button-1>", lambda e, tid=task_id, s=status_val: self.start_drag_task_teacher(e, tid, s))
                        card_frame.bind("<B1-Motion>", self.drag_task_teacher)
                        card_frame.bind("<ButtonRelease-1>", lambda e, tid=task_id: self.drop_task_teacher(e, tid, kanban_window, load_kanban_tasks))
                        
                        # Изменяем курсор при наведении на карточку
                        card_frame.config(cursor="hand2")
        
        # Загружаем задачи в канбан-доску
        load_kanban_tasks()
        
        # Кнопки управления (внизу окна)
        button_frame = tk.Frame(kanban_window, bg=COLORS['background'])
        button_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Button(button_frame, text="🔄 Обновить", bg=COLORS['info'], fg='white',
                 command=load_kanban_tasks, font=("Arial", 11)).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="➕ Создать задачу", bg=COLORS['success'], fg='white',
                 command=lambda: self.create_task_for_project_teacher(project_id, kanban_window, load_kanban_tasks),
                 font=("Arial", 11)).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="❌ Закрыть", bg=COLORS['danger'], fg='white',
                 command=kanban_window.destroy, font=("Arial", 11)).pack(side='right', padx=5)
    
    def start_drag_task_teacher(self, event, task_id, current_status):
        """Начало перетаскивания задачи (для руководителя)"""
        self.dragged_task = {
            'id': task_id,
            'current_status': current_status,
            'start_x': event.x_root,
            'start_y': event.y_root
        }
    
    def drag_task_teacher(self, event):
        """Перетаскивание задачи (для руководителя)"""
        pass
    
    def drop_task_teacher(self, event, task_id, parent_window, refresh_callback):
        """Окончание перетаскивания задачи (для руководителя)"""
        if not hasattr(self, 'dragged_task') or self.dragged_task['id'] != task_id:
            return
        
        # Определяем, в какую колонку была перетащена задача
        x, y = event.x_root, event.y_root
        
        # Проходим по всем колонкам и проверяем, находится ли курсор внутри колонки
        for status, column_frame in self.kanban_columns.items():
            # Получаем координаты колонки на экране
            col_x = column_frame.winfo_rootx()
            col_y = column_frame.winfo_rooty()
            col_width = column_frame.winfo_width()
            col_height = column_frame.winfo_height()
            
            if (col_x <= x <= col_x + col_width and 
                col_y <= y <= col_y + col_height):
                
                # Если статус изменился
                if status != self.dragged_task['current_status']:
                    # Обновляем статус задачи в БД
                    try:
                        update_task(task_id, status=status)
                        # Без сообщения, чтобы не мешать
                        refresh_callback()
                    except Exception as e:
                        messagebox.showerror("Ошибка", f"Не удалось изменить статус задачи: {str(e)}")
                break
        
        # Очищаем информацию о перетаскивании
        if hasattr(self, 'dragged_task'):
            del self.dragged_task
    
    def create_task_for_project_teacher(self, project_id, parent_window, refresh_callback):
        """Создание задачи для проекта (для руководителя) - только участники команды"""
        dialog = tk.Toplevel(parent_window)
        dialog.title("Создать задачу")
        dialog.geometry("500x400")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(parent_window)
        dialog.grab_set()
        
        tk.Label(dialog, text="Название задачи:", bg=COLORS['background']).pack(pady=(10, 5))
        title_entry = tk.Entry(dialog, width=50)
        title_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Описание:", bg=COLORS['background']).pack(pady=(5, 5))
        desc_text = tk.Text(dialog, height=5, width=50)
        desc_text.pack(pady=(0, 10))
        
        # Выбор исполнителя ТОЛЬКО из участников команды
        tk.Label(dialog, text="Исполнитель (только участники команды):", bg=COLORS['background']).pack(pady=(5, 5))
        
        executor_var = tk.StringVar()
        
        # Получаем участников команды проекта
        team_members = get_team_members_by_project(project_id)
        user_list = ["Не назначен"]
        
        for member in team_members:
            if len(member) >= 3:
                member_id, full_name, role = member[:3]
                if role == 'student':  # Только ученики, не руководителей
                    user_list.append(f"{member_id} - {full_name}")
        
        executor_combo = ttk.Combobox(dialog, textvariable=executor_var, values=user_list, width=48)
        executor_combo.pack(pady=(0, 20))
        executor_combo.current(0)
        
        def save_task():
            title = title_entry.get()
            description = desc_text.get("1.0", tk.END).strip()
            executor = executor_var.get()
            
            if not title:
                messagebox.showwarning("Внимание", "Введите название задачи")
                return
            
            try:
                executor_id = None
                if executor != "Не назначен":
                    executor_id = int(executor.split(' - ')[0])
                
                create_task(title, description, project_id, executor_id)
                messagebox.showinfo("Успех", "Задача успешно создана")
                dialog.destroy()
                refresh_callback()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать задачу: {str(e)}")
        
        tk.Button(dialog, text="Создать", bg=COLORS['success'], fg='white',
                 command=save_task).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def show_task_details_teacher(self, task_id):
        """Показать детали задачи (для руководителя)"""
        # Получаем данные задачи
        tasks = list_tasks()
        task_data = None
        for task in tasks:
            if task[0] == task_id:
                task_data = task
                break
        
        if not task_data:
            messagebox.showerror("Ошибка", "Задача не найдена")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Задача #{task_id}")
        dialog.geometry("500x400")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        task_id, title, description, status, due_date, executor_id, proj_id, project_name, executor_name = task_data
        
        tk.Label(dialog, text=f"Задача: {title}", font=("Arial", 14, "bold"), 
                bg=COLORS['background']).pack(pady=(10, 5))
        
        tk.Label(dialog, text=f"Статус: {status}", bg=COLORS['background']).pack(pady=(5, 5))
        
        if due_date:
            tk.Label(dialog, text=f"Срок: {due_date}", bg=COLORS['background']).pack(pady=(5, 5))
        
        if executor_name:
            tk.Label(dialog, text=f"Исполнитель: {executor_name}", bg=COLORS['background']).pack(pady=(5, 5))
        
        tk.Label(dialog, text="Описание:", font=("Arial", 11, "bold"), 
                bg=COLORS['background']).pack(pady=(10, 5))
        
        desc_text = tk.Text(dialog, height=10, width=60)
        desc_text.insert("1.0", description or "")
        desc_text.config(state='disabled')
        desc_text.pack(pady=(0, 10), padx=10)
        
        tk.Button(dialog, text="Закрыть", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(pady=10)
    
    def setup_tasks_tab(self):
        """Настройка вкладки задач (общий список)"""
        main_frame = tk.Frame(self.tab_tasks, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Панель управления
        control_frame = tk.Frame(main_frame, bg=COLORS['light'])
        control_frame.pack(fill='x', pady=(0, 10))
        
        tk.Button(
            control_frame, 
            text="Создать задачу", 
            bg=COLORS['success'], 
            fg='white',
            command=self.create_task_general
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Прикрепить файл", 
            bg=COLORS['info'], 
            fg='white',
            command=self.attach_file
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Обновить", 
            bg=COLORS['primary'], 
            fg='white',
            command=self.load_teacher_tasks
        ).pack(side='left', padx=5)
        
        # Список задач в Treeview
        tree_frame = tk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Название', 'Статус', 'Срок', 'Проект', 'Исполнитель')
        self.teacher_tasks_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.teacher_tasks_tree.heading(col, text=col)
            if col == 'ID':
                self.teacher_tasks_tree.column(col, width=50)
            else:
                self.teacher_tasks_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.teacher_tasks_tree.yview)
        self.teacher_tasks_tree.configure(yscrollcommand=scrollbar.set)
        
        self.teacher_tasks_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_teacher_tasks()
    
    def load_teacher_tasks(self):
        """Загрузка задач руководителя"""
        for item in self.teacher_tasks_tree.get_children():
            self.teacher_tasks_tree.delete(item)
        
        # Получаем все проекты руководителя
        projects = list_projects(self.user.id, 'teacher')
        for project in projects:
            project_id = project[0]
            tasks = list_tasks(project_id=project_id)
            
            for task in tasks:
                task_id, title, description, status, due_date, executor_id, project_id, project_name, executor_name = task
                self.teacher_tasks_tree.insert('', 'end', values=(
                    task_id, title, status, due_date or "Нет срока", project_name, executor_name or "Не назначен"
                ))
    
    def create_task_general(self):
        """Создание задачи (общий диалог)"""
        # Получаем проекты руководителя
        projects = list_projects(self.user.id, 'teacher')
        if not projects:
            messagebox.showwarning("Внимание", "Сначала создайте проект")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Создать задачу")
        dialog.geometry("500x400")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Выбор проекта
        tk.Label(dialog, text="Проект:", bg=COLORS['background']).pack(pady=(10, 5))
        
        project_var = tk.StringVar()
        project_list = [f"{p[0]} - {p[1]}" for p in projects]
        project_combo = ttk.Combobox(dialog, textvariable=project_var, values=project_list, width=50)
        project_combo.pack(pady=(0, 10))
        project_combo.current(0)
        
        # Поля формы
        tk.Label(dialog, text="Название задачи:", bg=COLORS['background']).pack(pady=(5, 5))
        title_entry = tk.Entry(dialog, width=50)
        title_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Описание:", bg=COLORS['background']).pack(pady=(5, 5))
        desc_text = tk.Text(dialog, height=5, width=50)
        desc_text.pack(pady=(0, 10))
        
        # Выбор исполнителя
        tk.Label(dialog, text="Исполнитель:", bg=COLORS['background']).pack(pady=(5, 5))
        
        executor_var = tk.StringVar()
        users = get_all_users_by_role('student')
        user_list = [f"{u[0]} - {u[1]}" for u in users]
        user_list.insert(0, "Не назначен")
        
        executor_combo = ttk.Combobox(dialog, textvariable=executor_var, values=user_list, width=48)
        executor_combo.pack(pady=(0, 20))
        executor_combo.current(0)
        
        def save_task():
            project = project_var.get()
            title = title_entry.get()
            description = desc_text.get("1.0", tk.END).strip()
            executor = executor_var.get()
            
            if not all([project, title]):
                messagebox.showwarning("Внимание", "Заполните обязательные поля")
                return
            
            try:
                project_id = int(project.split(' - ')[0])
                executor_id = None
                if executor != "Не назначен":
                    executor_id = int(executor.split(' - ')[0])
                
                create_task(title, description, project_id, executor_id)
                
                messagebox.showinfo("Успех", "Задача успешно создана")
                dialog.destroy()
                self.load_teacher_tasks()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать задачу: {str(e)}")
        
        tk.Button(dialog, text="Создать", bg=COLORS['success'], fg='white',
                 command=save_task).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def attach_file(self):
        """Прикрепление файла к задаче"""
        selection = self.teacher_tasks_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите задачу")
            return
        
        item = self.teacher_tasks_tree.item(selection[0])
        task_id = item['values'][0]
        
        file_path = filedialog.askopenfilename(title="Выберите файл")
        if file_path:
            try:
                add_attachment(task_id, file_path)
                messagebox.showinfo("Успех", "Файл успешно прикреплен")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось прикрепить файл: {str(e)}")
    
    def setup_team_tab(self):
        """Настройка вкладки команды"""
        main_frame = tk.Frame(self.tab_team, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Фрейм для выбора проекта
        project_frame = tk.Frame(main_frame, bg=COLORS['background'])
        project_frame.pack(fill='x', pady=(0, 10))
        
        # Метка и комбобокс выбора проекта
        tk.Label(project_frame, text="Выберите проект:", bg=COLORS['background']).pack(side='left', padx=(0, 5))
        
        self.team_project_var = tk.StringVar()
        
        self.team_project_combo = ttk.Combobox(
            project_frame, 
            textvariable=self.team_project_var, 
            width=30,
            state="readonly"
        )
        self.team_project_combo.pack(side='left', padx=(0, 10))
        self.team_project_combo.bind('<<ComboboxSelected>>', lambda e: self.load_team_members())
        
        # Кнопка обновления списка проектов
        tk.Button(project_frame, text="Обновить проекты", bg=COLORS['primary'], fg='white',
                 command=self.load_team_projects_and_select).pack(side='left')
        
        # Фрейм для кнопок управления командой
        button_frame = tk.Frame(main_frame, bg=COLORS['background'])
        button_frame.pack(fill='x', pady=(0, 10))
        
        # Кнопка добавления ученика в команду
        tk.Button(button_frame, text="Добавить ученика в команду", bg=COLORS['success'], fg='white',
                 command=self.add_student_to_team).pack(side='left', padx=(0, 10))
        
        # Кнопка удаления ученика из команды
        tk.Button(button_frame, text="Удалить ученика из команды", bg=COLORS['danger'], fg='white',
                 command=self.remove_student_from_team).pack(side='left')
        
        # Список участников команды
        tk.Label(main_frame, text="Участники команды:", bg=COLORS['background'], 
                font=("Arial", 11, "bold")).pack(anchor='w', pady=(0, 5))
        
        # Фрейм для списка участников с прокруткой
        list_frame = tk.Frame(main_frame)
        list_frame.pack(fill='both', expand=True)
        
        self.team_members_list = tk.Listbox(list_frame, font=("Arial", 11), height=12, selectmode='single')
        self.team_members_list.pack(side='left', fill='both', expand=True)
        
        # Добавляем прокрутку
        scrollbar = tk.Scrollbar(list_frame, command=self.team_members_list.yview)
        scrollbar.pack(side='right', fill='y')
        self.team_members_list.config(yscrollcommand=scrollbar.set)
        
        # Загружаем начальные данные
        self.load_team_projects_and_select()
    
    def load_team_projects_and_select(self):
        """Загрузка проектов и выбор первого проекта"""
        self.load_team_projects()
        
        # Если есть проекты, выбираем первый
        if hasattr(self, 'team_project_combo') and self.team_project_combo['values']:
            if len(self.team_project_combo['values']) > 0:
                self.team_project_combo.current(0)
                self.load_team_members()
            else:
                self.team_members_list.delete(0, tk.END)
                self.team_members_list.insert(tk.END, "У вас пока нет проектов")
        else:
            self.team_members_list.delete(0, tk.END)
            self.team_members_list.insert(tk.END, "У вас пока нет проектов")
    
    def load_team_projects(self):
        """Загрузка проектов для вкладки команды"""
        projects = list_projects(self.user.id, 'teacher')
        project_list = [f"{p[0]} - {p[1]}" for p in projects]
        
        if hasattr(self, 'team_project_combo'):
            current_value = self.team_project_var.get()
            self.team_project_combo['values'] = project_list
            
            if project_list:
                if current_value in project_list:
                    self.team_project_combo.set(current_value)
                else:
                    self.team_project_combo.current(0)
                    self.team_project_var.set(project_list[0])
            else:
                self.team_project_var.set("")
    
    def load_team_members(self):
        """Загрузка участников команды"""
        project_id = self.get_selected_team_project_id()
        if not project_id:
            self.team_members_list.delete(0, tk.END)
            self.team_members_list.insert(tk.END, "Выберите проект")
            return
        
        self.team_members_list.delete(0, tk.END)
        members = get_team_members_by_project(project_id)
        
        if not members:
            self.team_members_list.insert(tk.END, "В команде нет участников")
            return
            
        for member in members:
            if len(member) >= 3:
                member_id, full_name, role = member[:3]
                role_display = "Руководитель" if role == 'teacher' else "Участник"
                self.team_members_list.insert(tk.END, f"{full_name} ({role_display})")
    
    def get_selected_team_project_id(self):
        """Получение ID выбранного проекта для команды"""
        try:
            selection = self.team_project_var.get()
            if selection and ' - ' in selection:
                return int(selection.split(' - ')[0])
            return None
        except:
            return None
    
    def add_student_to_team(self):
        """Добавление ученика в команду существующего проекта"""
        project_id = self.get_selected_team_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        # Получаем ID команды проекта
        team_id = get_team_id_by_project(project_id)
        if not team_id:
            messagebox.showerror("Ошибка", "Команда проекта не найдена")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить ученика в команду")
        dialog.geometry("400x300")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Центрирование
        dialog.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text="Выберите ученика:", bg=COLORS['background']).pack(pady=(10, 5))
        
        # Список учеников
        student_var = tk.StringVar()
        students = get_all_users_by_role('student')
        student_list = [f"{s[0]} - {s[1]}" for s in students]
        
        if not student_list:
            messagebox.showwarning("Внимание", "В системе нет учеников")
            dialog.destroy()
            return
        
        student_combo = ttk.Combobox(dialog, textvariable=student_var, values=student_list, width=40)
        student_combo.pack(pady=(0, 20))
        student_combo.current(0)
        
        def add_student():
            try:
                student_text = student_var.get()
                if not student_text:
                    messagebox.showwarning("Внимание", "Выберите ученика")
                    return
                
                student_id = int(student_text.split(' - ')[0])
                
                # Проверяем, не состоит ли уже ученик в команде
                members = get_team_members_by_project(project_id)
                for member in members:
                    if len(member) > 0 and member[0] == student_id:
                        messagebox.showwarning("Внимание", "Этот ученик уже в команде")
                        return
                
                add_user_to_team(team_id, student_id)
                messagebox.showinfo("Успех", "Ученик добавлен в команду")
                dialog.destroy()
                self.load_team_members()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить ученика: {str(e)}")
        
        tk.Button(dialog, text="Добавить", bg=COLORS['success'], fg='white',
                 command=add_student).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def remove_student_from_team(self):
        """Удаление ученика из команды"""
        project_id = self.get_selected_team_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        selection = self.team_members_list.curselection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите ученика для удаления")
            return
        
        # Получаем текст выбранного ученика
        student_text = self.team_members_list.get(selection[0])
        if "Руководитель" in student_text:
            messagebox.showwarning("Внимание", "Нельзя удалить руководителя проекта")
            return
        
        try:
            # Извлекаем имя ученика из текста (формат: "ФИО (Участник)")
            full_name = student_text.split(' (')[0]
            
            # Находим ID ученика в БД
            conn = connect_db()
            cur = conn.cursor()
            try:
                cur.execute("SELECT id FROM users WHERE full_name = %s AND role = 'student'", (full_name,))
                student = cur.fetchone()
                if not student:
                    messagebox.showerror("Ошибка", "Ученик не найден")
                    return
                
                student_id = student[0]
                
                # Получаем ID команды проекта
                team_id = get_team_id_by_project(project_id)
                if not team_id:
                    messagebox.showerror("Ошибка", "Команда проекта не найдена")
                    return
                
                # Удаляем ученика из команды
                cur.execute("DELETE FROM team_members WHERE team_id = %s AND user_id = %s", (team_id, student_id))
                conn.commit()
                
                messagebox.showinfo("Успех", "Ученик удален из команды")
                self.load_team_members()
            finally:
                cur.close()
                conn.close()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить ученика: {str(e)}")
    
    def setup_board_tab(self):
        """Настройка вкладки доски для руководителя"""
        main_frame = tk.Frame(self.tab_board, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Панель инструментов
        toolbar = tk.Frame(main_frame, bg=COLORS['light'])
        toolbar.pack(fill='x', pady=(0, 10))
        
        # Выбор проекта
        tk.Label(toolbar, text="Проект:", bg=COLORS['light']).pack(side='left', padx=(10, 5))
        
        self.teacher_board_project_var = tk.StringVar()
        self.load_teacher_board_projects()
        
        self.teacher_board_project_combo = ttk.Combobox(
            toolbar, 
            textvariable=self.teacher_board_project_var, 
            width=30,
            state="readonly"
        )
        self.teacher_board_project_combo.pack(side='left', padx=5)
        self.teacher_board_project_combo.bind('<<ComboboxSelected>>', lambda e: self.load_teacher_board_content())
        
        # Кнопка обновления списка проектов
        tk.Button(toolbar, text="Обновить проекты", bg=COLORS['primary'], fg='white',
                 command=self.load_teacher_board_projects).pack(side='left', padx=5)
        
        # Кнопки инструментов
        tk.Button(toolbar, text="Добавить текст", bg=COLORS['success'], fg='white',
                 command=self.add_teacher_board_text).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Добавить ссылку", bg=COLORS['info'], fg='white',
                 command=self.add_teacher_board_link).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Добавить изображение", bg=COLORS['accent'], fg='white',
                 command=self.add_teacher_board_image).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Очистить доску", bg=COLORS['danger'], fg='white',
                 command=self.clear_teacher_board).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Обновить доску", bg=COLORS['warning'], fg='white',
                 command=self.load_teacher_board_content).pack(side='left', padx=5)
        
        # Фрейм для доски и чата
        board_chat_frame = tk.Frame(main_frame)
        board_chat_frame.pack(fill='both', expand=True)
        
        # Холст для доски
        self.teacher_board_canvas = tk.Canvas(board_chat_frame, bg='white', cursor="cross")
        self.teacher_board_canvas.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Переменные для рисования
        self.drawing = False
        self.last_x = None
        self.last_y = None
        self.line_width = 2
        self.drawing_color = 'black'
        
        # Привязка событий мыши
        self.teacher_board_canvas.bind("<Button-1>", self.start_draw_teacher)
        self.teacher_board_canvas.bind("<B1-Motion>", self.draw_teacher)
        self.teacher_board_canvas.bind("<ButtonRelease-1>", self.stop_draw_teacher)
        
        # Фрейм для чата
        chat_frame = tk.Frame(board_chat_frame, width=300)
        chat_frame.pack(side='right', fill='both')
        chat_frame.pack_propagate(False)
        
        tk.Label(chat_frame, text="Чат проекта", bg=COLORS['primary'], 
                fg='white', font=("Arial", 11, "bold")).pack(fill='x')
        
        # Область сообщений
        self.chat_text = tk.Text(chat_frame, height=20, state='disabled')
        self.chat_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Поле ввода сообщения
        input_frame = tk.Frame(chat_frame)
        input_frame.pack(fill='x', padx=5, pady=5)
        
        self.message_entry = tk.Entry(input_frame)
        self.message_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        self.message_entry.bind("<Return>", lambda e: self.send_message_teacher())
        
        tk.Button(input_frame, text="Отправить", bg=COLORS['success'], fg='white',
                 command=self.send_message_teacher).pack(side='right')
        
        # Загружаем начальное содержимое
        if hasattr(self, 'teacher_board_project_combo') and self.teacher_board_project_combo['values']:
            if len(self.teacher_board_project_combo['values']) > 0:
                self.teacher_board_project_combo.current(0)
                self.load_teacher_board_content()
    
    def load_teacher_board_projects(self):
        """Загрузка проектов руководителя для доски"""
        projects = list_projects(self.user.id, 'teacher')
        project_list = [f"{p[0]} - {p[1]}" for p in projects]
        
        if hasattr(self, 'teacher_board_project_combo'):
            current_value = self.teacher_board_project_var.get()
            self.teacher_board_project_combo['values'] = project_list
            
            # Сохраняем текущий выбор если он есть
            if current_value in project_list:
                self.teacher_board_project_combo.set(current_value)
            elif project_list:
                self.teacher_board_project_combo.current(0)
                self.teacher_board_project_var.set(project_list[0])
                self.load_teacher_board_content()
    
    def get_selected_teacher_board_project_id(self):
        """Получение ID выбранного проекта на доске руководителя"""
        selection = self.teacher_board_project_var.get()
        if selection:
            try:
                return int(selection.split(' - ')[0])
            except:
                return None
        return None
    
    def load_teacher_board_content(self):
        """Загрузка содержимого доски руководителя и чата"""
        project_id = self.get_selected_teacher_board_project_id()
        if not project_id:
            self.teacher_board_canvas.delete("all")
            self.chat_text.config(state='normal')
            self.chat_text.delete(1.0, tk.END)
            self.chat_text.config(state='disabled')
            return
        
        # Очищаем холст
        self.teacher_board_canvas.delete("all")
        
        # Загружаем элементы доски
        items = list_board_items(project_id)
        for item in items:
            item_id, content_type, content, x, y, author_id = item
            x = x or 10
            y = y or 10
            
            if content_type == 'text':
                self.teacher_board_canvas.create_text(
                    x, y, 
                    text=content, 
                    anchor='nw', 
                    font=("Arial", 12), 
                    fill='black',
                    tags=f"item_{item_id}"
                )
            elif content_type == 'link':
                self.teacher_board_canvas.create_text(
                    x, y, 
                    text=content, 
                    anchor='nw', 
                    font=("Arial", 12, "underline"), 
                    fill='blue',
                    tags=f"item_{item_id}"
                )
            elif content_type == 'draw':
                # Для рисунков показываем метку
                self.teacher_board_canvas.create_text(
                    x, y, 
                    text="[Рисунок]", 
                    anchor='nw', 
                    font=("Arial", 10), 
                    fill='gray',
                    tags=f"item_{item_id}"
                )
            elif content_type == 'image':
                # Для изображений показываем метку
                self.teacher_board_canvas.create_text(
                    x, y, 
                    text="[Изображение]", 
                    anchor='nw', 
                    font=("Arial", 10), 
                    fill='gray',
                    tags=f"item_{item_id}"
                )
        
        # Загружаем чат
        self.chat_text.config(state='normal')
        self.chat_text.delete(1.0, tk.END)
        
        messages = get_messages(project_id)
        for msg in messages:
            msg_id, content, sent_at, author = msg
            timestamp = sent_at.strftime("%H:%M")
            self.chat_text.insert(tk.END, f"[{timestamp}] {author}: {content}\n")
        
        self.chat_text.config(state='disabled')
        self.chat_text.see(tk.END)
    
    def start_draw_teacher(self, event):
        """Начало рисования (для руководителя)"""
        project_id = self.get_selected_teacher_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        self.drawing = True
        self.last_x = event.x
        self.last_y = event.y
    
    def draw_teacher(self, event):
        """Рисование (для руководителя)"""
        if self.drawing and self.last_x is not None and self.last_y is not None:
            # Рисуем линию
            self.teacher_board_canvas.create_line(
                self.last_x, self.last_y, event.x, event.y,
                fill=self.drawing_color, width=self.line_width
            )
            
            self.last_x = event.x
            self.last_y = event.y
    
    def stop_draw_teacher(self, event):
        """Окончание рисования (для руководителя)"""
        self.drawing = False
        self.last_x = None
        self.last_y = None
        
        # Сохраняем рисунок в БД
        project_id = self.get_selected_teacher_board_project_id()
        if project_id:
            add_board_item(
                project_id, 'draw', 
                f"drawing:{self.drawing_color}:{self.line_width}", 
                event.x, event.y, self.user.id
            )
    
    def add_teacher_board_text(self):
        """Добавление текста на доску руководителя"""
        project_id = self.get_selected_teacher_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        text = simpledialog.askstring("Добавить текст", "Введите текст для доски:")
        if text:
            import random
            x = random.randint(20, 500)
            y = random.randint(20, 300)
            
            self.teacher_board_canvas.create_text(
                x, y, 
                text=text, 
                anchor='nw', 
                font=("Arial", 12), 
                fill='black'
            )
            
            add_board_item(project_id, 'text', text, x, y, self.user.id)
    
    def add_teacher_board_link(self):
        """Добавление ссылки на доску руководителя"""
        project_id = self.get_selected_teacher_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        link = simpledialog.askstring("Добавить ссылку", "Введите URL ссылки:")
        if link:
            import random
            x = random.randint(20, 500)
            y = random.randint(20, 300)
            
            self.teacher_board_canvas.create_text(
                x, y, 
                text=link, 
                anchor='nw', 
                font=("Arial", 12, "underline"), 
                fill='blue'
            )
            
            add_board_item(project_id, 'link', link, x, y, self.user.id)
    
    def add_teacher_board_image(self):
        """Добавление изображения на доску руководителя"""
        project_id = self.get_selected_teacher_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        # Диалог выбора файла
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            import random
            x = random.randint(20, 500)
            y = random.randint(20, 300)
            
            self.teacher_board_canvas.create_text(
                x, y, 
                text=f"[Изображение: {os.path.basename(file_path)}]", 
                anchor='nw', 
                font=("Arial", 10), 
                fill='gray'
            )
            
            add_board_item(project_id, 'image', file_path, x, y, self.user.id)
    
    def clear_teacher_board(self):
        """Очистка доски руководителя"""
        project_id = self.get_selected_teacher_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        if messagebox.askyesno("Подтверждение", "Очистить всю доску проекта?"):
            clear_board(project_id)
            self.teacher_board_canvas.delete("all")
            messagebox.showinfo("Успех", "Доска очищена")
    
    def send_message_teacher(self):
        """Отправка сообщения в чат (для руководителя)"""
        project_id = self.get_selected_teacher_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        message = self.message_entry.get().strip()
        if message:
            send_message(project_id, self.user.id, message)
            self.message_entry.delete(0, tk.END)
            self.load_teacher_board_content()
    
    def setup_achievements_tab(self):
        """Настройка вкладки достижений"""
        main_frame = tk.Frame(self.tab_achievements, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Панель управления
        control_frame = tk.Frame(main_frame, bg=COLORS['light'])
        control_frame.pack(fill='x', pady=(0, 10))
        
        tk.Button(
            control_frame, 
            text="Создать достижение", 
            bg=COLORS['success'], 
            fg='white',
            command=self.create_achievement
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Назначить ученику", 
            bg=COLORS['info'], 
            fg='white',
            command=self.assign_achievement
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Обновить", 
            bg=COLORS['primary'], 
            fg='white',
            command=self.load_achievements
        ).pack(side='left', padx=5)
        
        # Список достижений
        self.achievements_list = tk.Listbox(main_frame, font=("Arial", 11))
        self.achievements_list.pack(fill='both', expand=True)
        
        self.load_achievements()
    
    def load_achievements(self):
        """Загрузка достижений руководителя"""
        self.achievements_list.delete(0, tk.END)
        
        conn = connect_db()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT id, title 
                FROM achievements 
                WHERE teacher_id = %s
                ORDER BY id
            """, (self.user.id,))
            
            achievements = cur.fetchall()
            for achievement in achievements:
                self.achievements_list.insert(tk.END, f"{achievement[0]}. {achievement[1]}")
        finally:
            cur.close()
            conn.close()
    
    def create_achievement(self):
        """Создание достижения"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Создать достижение")
        dialog.geometry("400x300")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Название:", bg=COLORS['background']).pack(pady=(10, 5))
        title_entry = tk.Entry(dialog, width=40)
        title_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Описание:", bg=COLORS['background']).pack(pady=(5, 5))
        desc_text = tk.Text(dialog, height=5, width=40)
        desc_text.pack(pady=(0, 20))
        
        def save_achievement():
            title = title_entry.get()
            description = desc_text.get("1.0", tk.END).strip()
            
            if not title:
                messagebox.showwarning("Внимание", "Введите название достижения")
                return
            
            try:
                create_achievement(title, description, self.user.id)
                messagebox.showinfo("Успех", "Достижение успешно создано")
                dialog.destroy()
                self.load_achievements()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать достижение: {str(e)}")
        
        tk.Button(dialog, text="Создать", bg=COLORS['success'], fg='white',
                 command=save_achievement).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def assign_achievement(self):
        """Назначение достижения ученику"""
        selection = self.achievements_list.curselection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите достижение")
            return
        
        achievement_text = self.achievements_list.get(selection[0])
        achievement_id = int(achievement_text.split('.')[0])
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Назначить достижение")
        dialog.geometry("400x200")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Выберите ученика:", bg=COLORS['background']).pack(pady=(10, 5))
        
        # Список учеников
        student_var = tk.StringVar()
        students = get_all_users_by_role('student')
        student_list = [f"{s[0]} - {s[1]}" for s in students]
        
        student_combo = ttk.Combobox(dialog, textvariable=student_var, values=student_list, width=40)
        student_combo.pack(pady=(0, 20))
        
        if student_list:
            student_combo.current(0)
        
        def assign():
            try:
                student_text = student_var.get()
                if not student_text:
                    messagebox.showwarning("Внимание", "Выберите ученика")
                    return
                
                student_id = int(student_text.split(' - ')[0])
                assign_achievement(student_id, achievement_id)
                messagebox.showinfo("Успех", "Достижение успешно назначено")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось назначить достижение: {str(e)}")
        
        tk.Button(dialog, text="Назначить", bg=COLORS['success'], fg='white',
                 command=assign).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)