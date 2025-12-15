# admin_views.py
# Классы окон администратора

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import os
import random

from config import COLORS
from database import *
from models import User, Project, Task, BoardItem
from views import BaseWindow


class AdminWindow(BaseWindow):
    """Окно администратора"""
    def __init__(self, user):
        super().__init__(user, f"Администратор — {user.full_name}")
        
        # Вкладки
        self.tab_projects = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_users = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_board = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_analytics = tk.Frame(self.notebook, bg=COLORS['background'])
        
        self.notebook.add(self.tab_projects, text="Проекты")
        self.notebook.add(self.tab_users, text="Пользователи")
        self.notebook.add(self.tab_board, text="Доска проектов")
        self.notebook.add(self.tab_analytics, text="Аналитика")
        
        self.setup_projects_tab()
        self.setup_users_tab()
        self.setup_board_tab()
        self.setup_analytics_tab()
        
        self.root.mainloop()
    
    def setup_projects_tab(self):
        """Настройка вкладки проектов"""
        # Панель управления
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
            text="Редактировать", 
            bg=COLORS['warning'], 
            fg='white',
            command=self.edit_project
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Удалить", 
            bg=COLORS['danger'], 
            fg='white',
            command=self.delete_project
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Обновить", 
            bg=COLORS['info'], 
            fg='white',
            command=self.load_projects
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Показать задачи", 
            bg=COLORS['accent'], 
            fg='white',
            command=self.show_project_tasks
        ).pack(side='left', padx=5)
        
        # Список проектов в Treeview
        tree_frame = tk.Frame(self.tab_projects)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        columns = ('ID', 'Название', 'Описание', 'Руководитель')
        self.projects_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.projects_tree.heading(col, text=col)
            if col == 'ID':
                self.projects_tree.column(col, width=50)
            elif col == 'Название':
                self.projects_tree.column(col, width=200)
            elif col == 'Описание':
                self.projects_tree.column(col, width=300)
            else:
                self.projects_tree.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.projects_tree.yview)
        self.projects_tree.configure(yscrollcommand=scrollbar.set)
        
        self.projects_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_projects()
    
    def load_projects(self):
        """Загрузка списка проектов"""
        for item in self.projects_tree.get_children():
            self.projects_tree.delete(item)
        
        projects_data = list_projects()
        for project_data in projects_data:
            self.projects_tree.insert('', 'end', values=project_data)
    
    def get_selected_project_id(self):
        """Получение ID выбранного проекта"""
        selection = self.projects_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите проект")
            return None
        
        item = self.projects_tree.item(selection[0])
        return item['values'][0]  # ID проекта
    
    def create_project_dialog(self):
        """Диалог создания проекта"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Создать проект")
        dialog.geometry("500x500")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Название проекта:", bg=COLORS['background']).pack(pady=(10, 5))
        name_entry = tk.Entry(dialog, width=50)
        name_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Описание:", bg=COLORS['background']).pack(pady=(5, 5))
        desc_text = tk.Text(dialog, height=5, width=50)
        desc_text.pack(pady=(0, 10))
        
        # Выбор руководителя
        tk.Label(dialog, text="Руководитель:", bg=COLORS['background']).pack(pady=(5, 5))
        
        teacher_var = tk.StringVar()
        teachers = get_all_users_by_role('teacher')
        teacher_list = [f"{t[0]} - {t[1]}" for t in teachers]
        
        teacher_combo = ttk.Combobox(dialog, textvariable=teacher_var, values=teacher_list, width=48)
        teacher_combo.pack(pady=(0, 10))
        
        if teacher_list:
            teacher_combo.current(0)
        
        # Выбор учеников для добавления в проект
        tk.Label(dialog, text="Добавить учеников в проект:", bg=COLORS['background']).pack(pady=(5, 5))
        
        # Фрейм для списка учеников с прокруткой
        students_frame = tk.Frame(dialog, height=150)
        students_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        self.project_students_listbox = tk.Listbox(students_frame, selectmode='multiple')
        self.project_students_listbox.pack(side='left', fill='both', expand=True)
        
        scrollbar = tk.Scrollbar(students_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.project_students_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.project_students_listbox.yview)
        
        # Заполняем список учеников
        students = get_all_users_by_role('student')
        for student in students:
            self.project_students_listbox.insert(tk.END, f"{student[0]} - {student[1]}")
        
        def save_project():
            name = name_entry.get()
            description = desc_text.get("1.0", tk.END).strip()
            teacher = teacher_var.get()
            
            if not name:
                messagebox.showwarning("Внимание", "Введите название проекта")
                return
            
            try:
                teacher_id = int(teacher.split(' - ')[0]) if teacher else None
                
                # Создаем проект
                project_id = create_project(name, description, teacher_id)
                
                # Добавляем выбранных учеников в команду
                selected_indices = self.project_students_listbox.curselection()
                if selected_indices:
                    team_id = get_team_id_by_project(project_id)
                    if team_id:
                        for index in selected_indices:
                            student_text = self.project_students_listbox.get(index)
                            student_id = int(student_text.split(' - ')[0])
                            add_user_to_team(team_id, student_id)
                
                messagebox.showinfo("Успех", "Проект успешно создан")
                dialog.destroy()
                self.load_projects()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать проект: {str(e)}")
        
        tk.Button(dialog, text="Создать", bg=COLORS['success'], fg='white',
                 command=save_project).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def edit_project(self):
        """Редактирование проекта"""
        project_id = self.get_selected_project_id()
        if not project_id:
            return
        
        # Получаем данные проекта
        conn = connect_db()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT name, description, teacher_id 
                FROM projects 
                WHERE id = %s
            """, (project_id,))
            project = cur.fetchone()
            
            if not project:
                messagebox.showerror("Ошибка", "Проект не найден")
                return
        finally:
            cur.close()
            conn.close()
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактировать проект")
        dialog.geometry("500x400")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Название проекта:", bg=COLORS['background']).pack(pady=(10, 5))
        name_entry = tk.Entry(dialog, width=50)
        name_entry.insert(0, project[0])
        name_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Описание:", bg=COLORS['background']).pack(pady=(5, 5))
        desc_text = tk.Text(dialog, height=5, width=50)
        desc_text.insert("1.0", project[1] or "")
        desc_text.pack(pady=(0, 10))
        
        tk.Label(dialog, text="ID руководителя:", bg=COLORS['background']).pack(pady=(5, 5))
        teacher_entry = tk.Entry(dialog, width=50)
        teacher_entry.insert(0, str(project[2]) if project[2] else "")
        teacher_entry.pack(pady=(0, 20))
        
        def save_changes():
            name = name_entry.get()
            description = desc_text.get("1.0", tk.END).strip()
            teacher_id = teacher_entry.get().strip()
            
            if not name:
                messagebox.showwarning("Внимание", "Введите название проекта")
                return
            
            try:
                teacher_id = int(teacher_id) if teacher_id else None
                update_project(project_id, name=name, description=description, teacher_id=teacher_id)
                messagebox.showinfo("Успех", "Проект успешно обновлен")
                dialog.destroy()
                self.load_projects()
            except ValueError:
                messagebox.showerror("Ошибка", "ID руководителя должен быть числом")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить проект: {str(e)}")
        
        tk.Button(dialog, text="Сохранить", bg=COLORS['success'], fg='white',
                 command=save_changes).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def delete_project(self):
        """Удаление проекта"""
        project_id = self.get_selected_project_id()
        if not project_id:
            return
        
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить проект?\nВсе связанные данные также будут удалены."):
            try:
                delete_project(project_id)
                messagebox.showinfo("Успех", "Проект успешно удален")
                self.load_projects()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить проект: {str(e)}")
    
    
    def show_project_tasks(self):
        """Показать задачи проекта в виде канбан-доски с перетаскиванием (полноэкранная)"""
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
        kanban_window.title(f"Задачи проекта: {project_name}")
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
                                command=lambda tid=task_id: self.show_task_details(tid),
                                bg=COLORS['info'], fg='white', font=("Arial", 7)).pack(pady=2)
                        
                        # Добавляем возможность перетаскивания для администратора
                        card_frame.bind("<Button-1>", lambda e, tid=task_id, s=status_val: self.start_drag_task(e, tid, s))
                        card_frame.bind("<B1-Motion>", self.drag_task)
                        card_frame.bind("<ButtonRelease-1>", lambda e, tid=task_id: self.drop_task(e, tid, kanban_window, load_kanban_tasks))
                        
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
                command=lambda: self.create_task_for_project(project_id, kanban_window, load_kanban_tasks),
                font=("Arial", 11)).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="❌ Закрыть", bg=COLORS['danger'], fg='white',
                command=kanban_window.destroy, font=("Arial", 11)).pack(side='right', padx=5)


    def start_drag_task(self, event, task_id, current_status):
        """Начало перетаскивания задачи"""
        self.dragged_task = {
            'id': task_id,
            'current_status': current_status,
            'start_x': event.x_root,
            'start_y': event.y_root
        }
    
    def drag_task(self, event):
        """Перетаскивание задачи"""
        pass  # Визуальная обратная связь может быть добавлена здесь
    
    def drop_task(self, event, task_id, parent_window, refresh_callback):
        """Окончание перетаскивания задачи"""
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
                        messagebox.showinfo("Успех", f"Статус задачи изменен на '{status}'")
                        refresh_callback()
                    except Exception as e:
                        messagebox.showerror("Ошибка", f"Не удалось изменить статус задачи: {str(e)}")
                break
        
        # Очищаем информацию о перетаскивании
        if hasattr(self, 'dragged_task'):
            del self.dragged_task
    
    def create_task_for_project(self, project_id, parent_window, refresh_callback):
        """Создание задачи для проекта"""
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
    
    def show_task_details(self, task_id):
        """Показать детали задачи"""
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
    
    def setup_users_tab(self):
        """Настройка вкладки пользователей"""
        # Панель управления с вкладками
        tab_control = ttk.Notebook(self.tab_users)
        tab_control.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Вкладка для руководителей
        teachers_tab = tk.Frame(tab_control, bg=COLORS['background'])
        tab_control.add(teachers_tab, text="Руководители")
        
        # Вкладка для учеников
        students_tab = tk.Frame(tab_control, bg=COLORS['background'])
        tab_control.add(students_tab, text="Ученики")
        
        # Настройка вкладки руководителей
        self.setup_teachers_subtab(teachers_tab)
        
        # Настройка вкладки учеников
        self.setup_students_subtab(students_tab)
    
    def setup_teachers_subtab(self, parent_tab):
        """Настройка подвкладки руководителей"""
        # Панель управления
        control_frame = tk.Frame(parent_tab, bg=COLORS['light'])
        control_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(
            control_frame, 
            text="Добавить руководителя", 
            bg=COLORS['success'], 
            fg='white',
            command=self.add_teacher
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Обновить", 
            bg=COLORS['info'], 
            fg='white',
            command=lambda: self.load_users_by_role('teacher')
        ).pack(side='left', padx=5)
        
        # Список руководителей в Treeview
        tree_frame = tk.Frame(parent_tab)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        columns = ('ID', 'ФИО', 'Логин')
        self.teachers_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.teachers_tree.heading(col, text=col)
            if col == 'ID':
                self.teachers_tree.column(col, width=50)
            else:
                self.teachers_tree.column(col, width=200)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.teachers_tree.yview)
        self.teachers_tree.configure(yscrollcommand=scrollbar.set)
        
        self.teachers_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_users_by_role('teacher')
    
    def setup_students_subtab(self, parent_tab):
        """Настройка подвкладки учеников"""
        # Панель управления
        control_frame = tk.Frame(parent_tab, bg=COLORS['light'])
        control_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(
            control_frame, 
            text="Добавить ученика", 
            bg=COLORS['success'], 
            fg='white',
            command=self.add_student
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Обновить", 
            bg=COLORS['info'], 
            fg='white',
            command=lambda: self.load_users_by_role('student')
        ).pack(side='left', padx=5)
        
        # Список учеников в Treeview
        tree_frame = tk.Frame(parent_tab)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        columns = ('ID', 'ФИО', 'Логин')
        self.students_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.students_tree.heading(col, text=col)
            if col == 'ID':
                self.students_tree.column(col, width=50)
            else:
                self.students_tree.column(col, width=200)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=scrollbar.set)
        
        self.students_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_users_by_role('student')
    
    def load_users_by_role(self, role):
        """Загрузка пользователей по роли"""
        if role == 'teacher':
            tree = self.teachers_tree
        else:
            tree = self.students_tree
        
        for item in tree.get_children():
            tree.delete(item)
        
        users = get_all_users_by_role(role)
        for user in users:
            tree.insert('', 'end', values=user[:3])  # Берем только первые 3 элемента: ID, ФИО, Логин
    
    def add_teacher(self):
        """Добавление нового руководителя"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить руководителя")
        dialog.geometry("400x300")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="ФИО:", bg=COLORS['background']).pack(pady=(10, 5))
        name_entry = tk.Entry(dialog, width=40)
        name_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Логин:", bg=COLORS['background']).pack(pady=(5, 5))
        login_entry = tk.Entry(dialog, width=40)
        login_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Пароль:", bg=COLORS['background']).pack(pady=(5, 5))
        pass_entry = tk.Entry(dialog, width=40, show="*")
        pass_entry.pack(pady=(0, 20))
        
        def save_teacher():
            full_name = name_entry.get()
            login = login_entry.get()
            password = pass_entry.get()
            
            if not all([full_name, login, password]):
                messagebox.showwarning("Внимание", "Заполните все поля")
                return
            
            try:
                create_user(login, password, full_name, 'teacher')
                messagebox.showinfo("Успех", "Руководитель успешно добавлен")
                dialog.destroy()
                self.load_users_by_role('teacher')
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить руководителя: {str(e)}")
        
        tk.Button(dialog, text="Сохранить", bg=COLORS['success'], fg='white',
                 command=save_teacher).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def add_student(self):
        """Добавление нового ученика"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить ученика")
        dialog.geometry("400x300")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="ФИО:", bg=COLORS['background']).pack(pady=(10, 5))
        name_entry = tk.Entry(dialog, width=40)
        name_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Логин:", bg=COLORS['background']).pack(pady=(5, 5))
        login_entry = tk.Entry(dialog, width=40)
        login_entry.pack(pady=(0, 10))
        
        tk.Label(dialog, text="Пароль:", bg=COLORS['background']).pack(pady=(5, 5))
        pass_entry = tk.Entry(dialog, width=40, show="*")
        pass_entry.pack(pady=(0, 20))
        
        def save_student():
            full_name = name_entry.get()
            login = login_entry.get()
            password = pass_entry.get()
            
            if not all([full_name, login, password]):
                messagebox.showwarning("Внимание", "Заполните все поля")
                return
            
            try:
                create_user(login, password, full_name, 'student')
                messagebox.showinfo("Успех", "Ученик успешно добавлен")
                dialog.destroy()
                self.load_users_by_role('student')
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить ученика: {str(e)}")
        
        tk.Button(dialog, text="Сохранить", bg=COLORS['success'], fg='white',
                 command=save_student).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def setup_board_tab(self):
        """Настройка вкладки доски с чатом"""
        main_frame = tk.Frame(self.tab_board, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Панель инструментов
        toolbar = tk.Frame(main_frame, bg=COLORS['light'])
        toolbar.pack(fill='x', pady=(0, 10))
        
        # Выбор проекта с кнопкой обновления
        tk.Label(toolbar, text="Проект:", bg=COLORS['light']).pack(side='left', padx=(10, 5))
        
        self.board_project_var = tk.StringVar()
        self.load_board_projects()
        
        self.board_project_combo = ttk.Combobox(
            toolbar, 
            textvariable=self.board_project_var, 
            width=30,
            state="readonly"
        )
        self.board_project_combo.pack(side='left', padx=5)
        self.board_project_combo.bind('<<ComboboxSelected>>', lambda e: self.load_board_content())
        
        # Кнопка обновления списка проектов
        tk.Button(toolbar, text="Обновить проекты", bg=COLORS['primary'], fg='white',
                 command=self.load_board_projects).pack(side='left', padx=5)
        
        # Кнопки инструментов
        tk.Button(toolbar, text="Добавить текст", bg=COLORS['success'], fg='white',
                 command=self.add_board_text).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Добавить ссылку", bg=COLORS['info'], fg='white',
                 command=self.add_board_link).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Добавить изображение", bg=COLORS['accent'], fg='white',
                 command=self.add_board_image).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Очистить доску", bg=COLORS['danger'], fg='white',
                 command=self.clear_board).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Обновить доску", bg=COLORS['warning'], fg='white',
                 command=self.load_board_content).pack(side='left', padx=5)
        
        # Фрейм для доски и чата
        board_chat_frame = tk.Frame(main_frame)
        board_chat_frame.pack(fill='both', expand=True)
        
        # Холст для доски
        self.board_canvas = tk.Canvas(board_chat_frame, bg='white', cursor="cross")
        self.board_canvas.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Переменные для рисования
        self.drawing = False
        self.last_x = None
        self.last_y = None
        self.line_width = 2
        self.drawing_color = 'black'
        
        # Привязка событий мыши
        self.board_canvas.bind("<Button-1>", self.start_draw)
        self.board_canvas.bind("<B1-Motion>", self.draw)
        self.board_canvas.bind("<ButtonRelease-1>", self.stop_draw)
        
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
        self.message_entry.bind("<Return>", lambda e: self.send_message())
        
        tk.Button(input_frame, text="Отправить", bg=COLORS['success'], fg='white',
                 command=self.send_message).pack(side='right')
        
        # Загружаем начальное содержимое
        if hasattr(self, 'board_project_combo') and self.board_project_combo['values']:
            if len(self.board_project_combo['values']) > 0:
                self.board_project_combo.current(0)
                self.load_board_content()
    
    def load_board_projects(self):
        """Загрузка списка проектов для доски"""
        projects = list_projects()
        project_list = [f"{p[0]} - {p[1]}" for p in projects]
        
        if hasattr(self, 'board_project_combo'):
            current_value = self.board_project_var.get()
            self.board_project_combo['values'] = project_list
            
            # Сохраняем текущий выбор если он есть
            if current_value in project_list:
                self.board_project_combo.set(current_value)
            elif project_list:
                self.board_project_combo.current(0)
                self.load_board_content()
    
    def get_selected_board_project_id(self):
        """Получение ID выбранного проекта на доске"""
        selection = self.board_project_var.get()
        if selection:
            try:
                return int(selection.split(' - ')[0])
            except:
                return None
        return None
    
    def load_board_content(self):
        """Загрузка содержимого доски и чата"""
        project_id = self.get_selected_board_project_id()
        if not project_id:
            self.board_canvas.delete("all")
            self.chat_text.config(state='normal')
            self.chat_text.delete(1.0, tk.END)
            self.chat_text.config(state='disabled')
            return
        
        # Очищаем холст
        self.board_canvas.delete("all")
        
        # Загружаем элементы доски
        items = list_board_items(project_id)
        for item in items:
            item_id, content_type, content, x, y, author_id = item
            x = x or 10
            y = y or 10
            
            if content_type == 'text':
                self.board_canvas.create_text(
                    x, y, 
                    text=content, 
                    anchor='nw', 
                    font=("Arial", 12), 
                    fill='black',
                    tags=f"item_{item_id}"
                )
            elif content_type == 'link':
                self.board_canvas.create_text(
                    x, y, 
                    text=content, 
                    anchor='nw', 
                    font=("Arial", 12, "underline"), 
                    fill='blue',
                    tags=f"item_{item_id}"
                )
            elif content_type == 'draw':
                # Для рисунков показываем метку
                self.board_canvas.create_text(
                    x, y, 
                    text="[Рисунок]", 
                    anchor='nw', 
                    font=("Arial", 10), 
                    fill='gray',
                    tags=f"item_{item_id}"
                )
            elif content_type == 'image':
                # Для изображений показываем метку
                self.board_canvas.create_text(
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
    
    def start_draw(self, event):
        """Начало рисования"""
        project_id = self.get_selected_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        self.drawing = True
        self.last_x = event.x
        self.last_y = event.y
    
    def draw(self, event):
        """Рисование"""
        if self.drawing and self.last_x is not None and self.last_y is not None:
            # Рисуем линию
            self.board_canvas.create_line(
                self.last_x, self.last_y, event.x, event.y,
                fill=self.drawing_color, width=self.line_width
            )
            
            self.last_x = event.x
            self.last_y = event.y
    
    def stop_draw(self, event):
        """Окончание рисования"""
        self.drawing = False
        self.last_x = None
        self.last_y = None
        
        # Сохраняем рисунок в БД
        project_id = self.get_selected_board_project_id()
        if project_id:
            add_board_item(
                project_id, 'draw', 
                f"drawing:{self.drawing_color}:{self.line_width}", 
                event.x, event.y, self.user.id
            )
    
    def add_board_text(self):
        """Добавление текста на доску"""
        project_id = self.get_selected_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        text = simpledialog.askstring("Добавить текст", "Введите текст для доски:")
        if text:
            import random
            x = random.randint(20, 500)
            y = random.randint(20, 300)
            
            # Добавляем на холст
            self.board_canvas.create_text(
                x, y, 
                text=text, 
                anchor='nw', 
                font=("Arial", 12), 
                fill='black'
            )
            
            # Сохраняем в БД
            add_board_item(project_id, 'text', text, x, y, self.user.id)
    
    def add_board_link(self):
        """Добавление ссылки на доску"""
        project_id = self.get_selected_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        link = simpledialog.askstring("Добавить ссылку", "Введите URL ссылки:")
        if link:
            import random
            x = random.randint(20, 500)
            y = random.randint(20, 300)
            
            # Добавляем на холст
            self.board_canvas.create_text(
                x, y, 
                text=link, 
                anchor='nw', 
                font=("Arial", 12, "underline"), 
                fill='blue'
            )
            
            # Сохраняем в БД
            add_board_item(project_id, 'link', link, x, y, self.user.id)
    
    def add_board_image(self):
        """Добавление изображения на доску"""
        project_id = self.get_selected_board_project_id()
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
            
            # Добавляем метку на холст (само изображение не загружаем для простоты)
            self.board_canvas.create_text(
                x, y, 
                text=f"[Изображение: {os.path.basename(file_path)}]", 
                anchor='nw', 
                font=("Arial", 10), 
                fill='gray'
            )
            
            # Сохраняем в БД
            add_board_item(project_id, 'image', file_path, x, y, self.user.id)
    
    def clear_board(self):
        """Очистка доски"""
        project_id = self.get_selected_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        if messagebox.askyesno("Подтверждение", "Очистить всю доску проекта?"):
            clear_board(project_id)
            self.board_canvas.delete("all")
            messagebox.showinfo("Успех", "Доска очищена")
    
    def send_message(self):
        """Отправка сообщения в чат"""
        project_id = self.get_selected_board_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        message = self.message_entry.get().strip()
        if message:
            send_message(project_id, self.user.id, message)
            self.message_entry.delete(0, tk.END)
            self.load_board_content()
    
    def setup_analytics_tab(self):
        """Настройка вкладки аналитики"""
        main_frame = tk.Frame(self.tab_analytics, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="Аналитика и статистика", 
                font=("Arial", 16, "bold"), bg=COLORS['background']).pack(pady=(0, 20))
        
        # Фрейм для статистики с вкладками
        stats_notebook = ttk.Notebook(main_frame)
        stats_notebook.pack(fill='both', expand=True)
        
        # Вкладка общей статистики
        general_tab = tk.Frame(stats_notebook, bg=COLORS['background'])
        stats_notebook.add(general_tab, text="Общая статистика")
        
        # Вкладка статистики по дням
        daily_tab = tk.Frame(stats_notebook, bg=COLORS['background'])
        stats_notebook.add(daily_tab, text="Статистика по дням")
        
        self.setup_general_stats_tab(general_tab)
        self.setup_daily_stats_tab(daily_tab)
    
    def setup_general_stats_tab(self, parent_tab):
        """Настройка вкладки общей статистики"""
        # Фрейм для статистики
        stats_frame = tk.Frame(parent_tab, bg=COLORS['light'], relief='ridge', borderwidth=2)
        stats_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.general_stats_text = tk.Text(stats_frame, height=15, width=60)
        self.general_stats_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Button(parent_tab, text="Обновить статистику", bg=COLORS['info'], fg='white',
                 command=self.update_general_stats).pack(pady=10)
        
        self.update_general_stats()
    
    def update_general_stats(self):
        """Обновление общей статистики"""
        conn = connect_db()
        cur = conn.cursor()
        
        try:
            # Статистика пользователей
            cur.execute("SELECT role, COUNT(*) FROM users GROUP BY role")
            user_stats = cur.fetchall()
            
            # Статистика проектов
            cur.execute("SELECT COUNT(*) FROM projects")
            project_count = cur.fetchone()[0]
            
            # Статистика задач
            cur.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
            task_stats = cur.fetchall()
            
            # Статистика сообщений
            cur.execute("SELECT COUNT(*) FROM messages")
            message_count = cur.fetchone()[0]
            
            # Статистика по командам
            cur.execute("SELECT COUNT(*) FROM teams")
            team_count = cur.fetchone()[0]
            
            self.general_stats_text.delete(1.0, tk.END)
            self.general_stats_text.insert(tk.END, "📊 ОБЩАЯ СТАТИСТИКА СИСТЕМЫ\n")
            self.general_stats_text.insert(tk.END, "="*40 + "\n\n")
            
            self.general_stats_text.insert(tk.END, "👥 Пользователи:\n")
            for role, count in user_stats:
                self.general_stats_text.insert(tk.END, f"  • {role}: {count}\n")
            
            self.general_stats_text.insert(tk.END, f"\n📁 Проекты: {project_count}\n")
            self.general_stats_text.insert(tk.END, f"👥 Команды: {team_count}\n")
            
            self.general_stats_text.insert(tk.END, "\n📝 Задачи:\n")
            total_tasks = 0
            for status, count in task_stats:
                self.general_stats_text.insert(tk.END, f"  • {status}: {count}\n")
                total_tasks += count
            
            self.general_stats_text.insert(tk.END, f"  • Всего задач: {total_tasks}\n")
            
            self.general_stats_text.insert(tk.END, f"\n💬 Сообщения: {message_count}\n")
            
            # Процент выполненных задач
            if total_tasks > 0:
                done_tasks = 0
                for status, count in task_stats:
                    if status == 'done':
                        done_tasks = count
                        break
                completion_rate = (done_tasks / total_tasks) * 100
                self.general_stats_text.insert(tk.END, f"\n🎯 Процент выполнения задач: {completion_rate:.1f}%\n")
            
        finally:
            cur.close()
            conn.close()
    
    def setup_daily_stats_tab(self, parent_tab):
        """Настройка вкладки статистики по дням"""
        # Фрейм для статистики
        stats_frame = tk.Frame(parent_tab, bg=COLORS['light'], relief='ridge', borderwidth=2)
        stats_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.daily_stats_text = tk.Text(stats_frame, height=15, width=60)
        self.daily_stats_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Button(parent_tab, text="Обновить статистику", bg=COLORS['info'], fg='white',
                 command=self.update_daily_stats).pack(pady=10)
        
        self.update_daily_stats()
    
    def update_daily_stats(self):
        """Обновление статистики по дням"""
        conn = connect_db()
        cur = conn.cursor()
        
        try:
            # Статистика задач по дням за последнюю неделю
            daily_stats = get_tasks_by_day()
            
            self.daily_stats_text.delete(1.0, tk.END)
            self.daily_stats_text.insert(tk.END, "📅 СТАТИСТИКА ЗАДАЧ ПО ДНЯМ (ЗА ПОСЛЕДНЮЮ НЕДЕЛЮ)\n")
            self.daily_stats_text.insert(tk.END, "="*50 + "\n\n")
            
            if not daily_stats:
                self.daily_stats_text.insert(tk.END, "Нет данных за последнюю неделю\n")
            else:
                total_tasks_week = 0
                total_completed_week = 0
                
                for day_data in daily_stats:
                    day, total_tasks, completed_tasks = day_data
                    if day:
                        day_str = day.strftime("%d.%m.%Y")
                        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
                        
                        self.daily_stats_text.insert(tk.END, f"📅 {day_str}:\n")
                        self.daily_stats_text.insert(tk.END, f"  Всего задач: {total_tasks}\n")
                        self.daily_stats_text.insert(tk.END, f"  Выполнено: {completed_tasks}\n")
                        self.daily_stats_text.insert(tk.END, f"  Процент выполнения: {completion_rate:.1f}%\n")
                        self.daily_stats_text.insert(tk.END, "-"*30 + "\n")
                        
                        total_tasks_week += total_tasks
                        total_completed_week += completed_tasks
                
                if total_tasks_week > 0:
                    overall_completion = (total_completed_week / total_tasks_week) * 100
                    self.daily_stats_text.insert(tk.END, f"\n📊 ИТОГО ЗА НЕДЕЛЮ:\n")
                    self.daily_stats_text.insert(tk.END, f"  Всего задач: {total_tasks_week}\n")
                    self.daily_stats_text.insert(tk.END, f"  Выполнено: {total_completed_week}\n")
                    self.daily_stats_text.insert(tk.END, f"  Общий процент выполнения: {overall_completion:.1f}%\n")
            
        finally:
            cur.close()
            conn.close()