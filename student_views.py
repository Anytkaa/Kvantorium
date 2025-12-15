# student_views.py
# Классы окон ученика

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import os
import random

from config import COLORS
from database import *
from models import User, Project, Task, BoardItem
from views import BaseWindow


class StudentWindow(BaseWindow):
    """Окно ученика"""
    def __init__(self, user):
        super().__init__(user, f"Ученик — {user.full_name}")
        
        # Вкладки
        self.tab_projects = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_tasks = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_team = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_board = tk.Frame(self.notebook, bg=COLORS['background'])
        self.tab_achievements = tk.Frame(self.notebook, bg=COLORS['background'])
        
        self.notebook.add(self.tab_projects, text="Мои проекты")
        self.notebook.add(self.tab_tasks, text="Мои задачи")
        self.notebook.add(self.tab_team, text="Моя команда")
        self.notebook.add(self.tab_board, text="Доска проекта")
        self.notebook.add(self.tab_achievements, text="Мои достижения")
        
        self.setup_projects_tab()
        self.setup_tasks_tab()
        self.setup_team_tab()
        self.setup_board_tab()
        self.setup_achievements_tab()
        
        self.root.mainloop()
    
    def setup_projects_tab(self):
        """Настройка вкладки проектов ученика"""
        main_frame = tk.Frame(self.tab_projects, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="Мои проекты", 
                font=("Arial", 16, "bold"), bg=COLORS['background']).pack(pady=(0, 10))
        
        # Treeview для проектов
        tree_frame = tk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Название', 'Описание', 'Руководитель', 'Участники')
        self.student_projects_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.student_projects_tree.heading(col, text=col)
            if col == 'ID':
                self.student_projects_tree.column(col, width=50)
            elif col == 'Название':
                self.student_projects_tree.column(col, width=200)
            elif col == 'Руководитель':
                self.student_projects_tree.column(col, width=150)
            else:
                self.student_projects_tree.column(col, width=250)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.student_projects_tree.yview)
        self.student_projects_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_projects_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Кнопка обновления
        tk.Button(main_frame, text="Обновить проекты", bg=COLORS['info'], fg='white',
                 command=self.load_student_projects).pack(pady=10)
        
        self.load_student_projects()

    def load_student_projects(self):
        """Загрузка проектов ученика"""
        for item in self.student_projects_tree.get_children():
            self.student_projects_tree.delete(item)
        
        # Используем существующую функцию list_projects для ученика
        projects_data = list_projects(self.user.id, 'student')
        for project_data in projects_data:
            project_id, name, description, teacher_name = project_data
            
            # Получаем участников команды
            members = get_team_members_by_project(project_id)
            member_names = []
            for member in members:
                if len(member) >= 3:
                    member_id, full_name, role = member[:3]
                    member_names.append(full_name)
            
            members_str = ", ".join(member_names) if member_names else "Нет участников"
            
            self.student_projects_tree.insert('', 'end', values=(
                project_id, name, description or "", teacher_name or "Не назначен", members_str
            ))
    
    def setup_tasks_tab(self):
        """Настройка вкладки задач ученика"""
        main_frame = tk.Frame(self.tab_tasks, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Панель управления
        control_frame = tk.Frame(main_frame, bg=COLORS['light'])
        control_frame.pack(fill='x', pady=(0, 10))
        
        tk.Button(
            control_frame, 
            text="Отметить выполненной", 
            bg=COLORS['success'], 
            fg='white',
            command=self.mark_task_done
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Прикрепить файл", 
            bg=COLORS['info'], 
            fg='white',
            command=self.attach_file_to_task
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Обновить", 
            bg=COLORS['primary'], 
            fg='white',
            command=self.load_student_tasks
        ).pack(side='left', padx=5)
        
        tk.Button(
            control_frame, 
            text="Показать канбан", 
            bg=COLORS['accent'], 
            fg='white',
            command=self.show_student_kanban
        ).pack(side='left', padx=5)
        
        # Список задач в Treeview
        tree_frame = tk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Название', 'Статус', 'Срок', 'Проект')
        self.student_tasks_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.student_tasks_tree.heading(col, text=col)
            if col == 'ID':
                self.student_tasks_tree.column(col, width=50)
            else:
                self.student_tasks_tree.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.student_tasks_tree.yview)
        self.student_tasks_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_tasks_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_student_tasks()
    
    def load_student_tasks(self):
        """Загрузка задач ученика"""
        for item in self.student_tasks_tree.get_children():
            self.student_tasks_tree.delete(item)
        
        tasks_data = list_tasks(executor_id=self.user.id)
        for task_data in tasks_data:
            task_id, title, description, status, due_date, executor_id, project_id, project_name, executor_name = task_data
            self.student_tasks_tree.insert('', 'end', values=(
                task_id, title, status, due_date or "Нет срока", project_name
            ))
    
    def mark_task_done(self):
        """Отметка задачи как выполненной"""
        selection = self.student_tasks_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите задачу")
            return
        
        item = self.student_tasks_tree.item(selection[0])
        task_id = item['values'][0]
        
        try:
            update_task(task_id, status='done')
            messagebox.showinfo("Успех", "Задача отмечена как выполненная")
            self.load_student_tasks()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить задачу: {str(e)}")
    
    def attach_file_to_task(self):
        """Прикрепление файла к задаче учеником"""
        selection = self.student_tasks_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите задачу")
            return
        
        item = self.student_tasks_tree.item(selection[0])
        task_id = item['values'][0]
        
        file_path = filedialog.askopenfilename(title="Выберите файл результата")
        if file_path:
            try:
                add_attachment(task_id, file_path)
                messagebox.showinfo("Успех", "Файл успешно прикреплен")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось прикрепить файл: {str(e)}")
    
    def show_student_kanban(self):
        """Показать канбан-доску для ученика с перетаскиванием"""
        # Получаем проекты ученика
        projects_data = list_projects(self.user.id, 'student')
        if not projects_data:
            messagebox.showwarning("Внимание", "Вы не участвуете ни в одном проекте")
            return
        
        # Диалог выбора проекта
        dialog = tk.Toplevel(self.root)
        dialog.title("Выберите проект")
        dialog.geometry("400x200")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Выберите проект для канбан-доски:", 
                bg=COLORS['background']).pack(pady=(10, 5))
        
        project_var = tk.StringVar()
        project_list = [f"{p[0]} - {p[1]}" for p in projects_data]
        project_combo = ttk.Combobox(dialog, textvariable=project_var, 
                                   values=project_list, width=40, state="readonly")
        project_combo.pack(pady=(0, 20))
        if project_list:
            project_combo.current(0)
        
        def open_kanban():
            project_text = project_var.get()
            if not project_text:
                messagebox.showwarning("Внимание", "Выберите проект")
                return
            
            try:
                project_id = int(project_text.split(' - ')[0])
                project_name = project_text.split(' - ')[1]
                dialog.destroy()
                self.open_kanban_for_project(project_id, project_name)
            except:
                messagebox.showerror("Ошибка", "Неверный формат проекта")
        
        tk.Button(dialog, text="Открыть канбан", bg=COLORS['success'], fg='white',
                 command=open_kanban).pack(side='left', padx=20, pady=10)
        tk.Button(dialog, text="Отмена", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(side='right', padx=20, pady=10)
    
    def open_kanban_for_project(self, project_id, project_name):
        """Открытие канбан-доски для конкретного проекта (полноэкранная)"""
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
                                command=lambda tid=task_id: self.show_task_details_student(tid),
                                bg=COLORS['info'], fg='white', font=("Arial", 7)).pack(pady=2)
                        
                        # Добавляем возможность перетаскивания ВСЕХ задач ученика
                        if executor_id == self.user.id:  # Только свои задачи можно перетаскивать
                            card_frame.bind("<Button-1>", lambda e, tid=task_id, s=status_val: self.start_drag_task_student(e, tid, s))
                            card_frame.bind("<B1-Motion>", self.drag_task_student)
                            card_frame.bind("<ButtonRelease-1>", lambda e, tid=task_id: self.drop_task_student(e, tid, kanban_window, load_kanban_tasks))
                            card_frame.config(cursor="hand2")
                        else:
                            card_frame.config(cursor="arrow")
        
        # Загружаем задачи в канбан-доску
        load_kanban_tasks()
        
        # Кнопки управления (внизу окна)
        button_frame = tk.Frame(kanban_window, bg=COLORS['background'])
        button_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Button(button_frame, text="🔄 Обновить", bg=COLORS['info'], fg='white',
                 command=load_kanban_tasks, font=("Arial", 11)).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="❌ Закрыть", bg=COLORS['danger'], fg='white',
                 command=kanban_window.destroy, font=("Arial", 11)).pack(side='right', padx=5)
    
    def start_drag_task_student(self, event, task_id, current_status):
        """Начало перетаскивания задачи (для ученика)"""
        self.dragged_task = {
            'id': task_id,
            'current_status': current_status,
            'start_x': event.x_root,
            'start_y': event.y_root
        }
    
    def drag_task_student(self, event):
        """Перетаскивание задачи (для ученика)"""
        pass
    
    def drop_task_student(self, event, task_id, parent_window, refresh_callback):
        """Окончание перетаскивания задачи (для ученика) - упрощенная версия"""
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
                    # Ученик может менять статус только своих задач
                    tasks = list_tasks(executor_id=self.user.id)
                    task_found = False
                    for task in tasks:
                        if task[0] == task_id:
                            task_found = True
                            break
                    
                    if not task_found:
                        messagebox.showwarning("Внимание", "Вы можете изменять статус только своих задач")
                        return
                    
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
    
    def show_task_details_student(self, task_id):
        """Показать детали задачи (для ученика)"""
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
        
        # Показать вложения
        attachments = list_attachments(task_id)
        if attachments:
            tk.Label(dialog, text="Вложения:", font=("Arial", 11, "bold"), 
                    bg=COLORS['background']).pack(pady=(10, 5))
            
            for attachment in attachments:
                att_id, file_name, file_path = attachment
                tk.Label(dialog, text=f"• {file_name}", bg=COLORS['background']).pack(anchor='w', padx=20)
        
        tk.Button(dialog, text="Закрыть", bg=COLORS['danger'], fg='white',
                 command=dialog.destroy).pack(pady=10)
    
    def setup_team_tab(self):
        """Настройка вкладки команды ученика"""
        main_frame = tk.Frame(self.tab_team, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Выбор проекта
        tk.Label(main_frame, text="Выберите проект:", bg=COLORS['background']).pack(anchor='w', pady=(0, 5))
        
        self.team_project_var = tk.StringVar()
        
        # Фрейм для выбора проекта и кнопки чата
        project_frame = tk.Frame(main_frame, bg=COLORS['background'])
        project_frame.pack(fill='x', pady=(0, 10))
        
        self.team_project_combo = ttk.Combobox(
            project_frame, 
            textvariable=self.team_project_var, 
            width=40,
            state="readonly"
        )
        self.team_project_combo.pack(side='left', padx=(0, 10))
        self.team_project_combo.bind('<<ComboboxSelected>>', lambda e: self.load_team_members_student())
        
        # Кнопка открытия чата проекта
        tk.Button(project_frame, text="Открыть чат проекта", bg=COLORS['accent'], fg='white',
                 command=self.open_project_chat).pack(side='left')
        
        # Область для отображения команды
        team_frame = tk.LabelFrame(main_frame, text="Состав команды", bg=COLORS['background'])
        team_frame.pack(fill='both', expand=True)
        
        # Treeview для участников команды
        tree_frame = tk.Frame(team_frame)
        tree_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        columns = ('ID', 'ФИО', 'Роль в проекте', 'Логин')
        self.team_members_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.team_members_tree.heading(col, text=col)
            if col == 'ID':
                self.team_members_tree.column(col, width=50)
            else:
                self.team_members_tree.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.team_members_tree.yview)
        self.team_members_tree.configure(yscrollcommand=scrollbar.set)
        
        self.team_members_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Загружаем проекты ученика
        self.load_student_projects_for_team()

    def load_student_projects_for_team(self):
        """Загрузка проектов для вкладки команды"""
        projects = list_projects(self.user.id, 'student')
        project_list = [f"{p[0]} - {p[1]}" for p in projects]
        
        if hasattr(self, 'team_project_combo'):
            self.team_project_combo['values'] = project_list
            if project_list:
                self.team_project_combo.current(0)
                self.load_team_members_student()

    def load_team_members_student(self):
        """Загрузка участников команды для ученика"""
        for item in self.team_members_tree.get_children():
            self.team_members_tree.delete(item)
        
        project_id = self.get_selected_team_project_id()
        if not project_id:
            return
        
        members = get_team_members_by_project(project_id)
        for member in members:
            # Проверяем количество элементов в кортеже
            if len(member) >= 4:
                member_id, full_name, role, login = member[:4]
                # Определяем роль в проекте
                role_in_project = "Руководитель" if role == 'teacher' else "Участник"
                self.team_members_tree.insert('', 'end', values=(
                    member_id, full_name, role_in_project, login
                ))
            else:
                # Если структура данных другая
                if len(member) >= 3:
                    member_id, full_name, role = member[:3]
                    role_in_project = "Руководитель" if role == 'teacher' else "Участник"
                    self.team_members_tree.insert('', 'end', values=(
                        member_id, full_name, role_in_project, "-"
                    ))

    def get_selected_team_project_id(self):
        """Получение ID выбранного проекта для команды"""
        selection = self.team_project_var.get()
        if selection:
            try:
                return int(selection.split(' - ')[0])
            except:
                return None
        return None

    def open_project_chat(self):
        """Открытие чата проекта"""
        project_id = self.get_selected_team_project_id()
        if not project_id:
            messagebox.showwarning("Внимание", "Выберите проект")
            return
        
        # Получаем данные проекта
        conn = connect_db()
        cur = conn.cursor()
        try:
            cur.execute("SELECT name FROM projects WHERE id = %s", (project_id,))
            project = cur.fetchone()
            if project:
                project_name = project[0]
                
                # Создаем окно чата
                chat_window = tk.Toplevel(self.root)
                chat_window.title(f"Чат проекта: {project_name}")
                chat_window.geometry("500x400")
                chat_window.configure(bg=COLORS['background'])
                
                tk.Label(chat_window, text=f"Чат проекта: {project_name}", 
                        font=("Arial", 14, "bold"), bg=COLORS['background']).pack(pady=10)
                
                # Область сообщений
                chat_text = tk.Text(chat_window, height=20, state='disabled')
                chat_text.pack(fill='both', expand=True, padx=10, pady=5)
                
                # Поле ввода
                input_frame = tk.Frame(chat_window)
                input_frame.pack(fill='x', padx=10, pady=5)
                
                message_entry = tk.Entry(input_frame)
                message_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
                message_entry.bind("<Return>", lambda e: self.send_chat_message(project_id, message_entry, chat_text, chat_window))
                
                tk.Button(input_frame, text="Отправить", bg=COLORS['success'], fg='white',
                         command=lambda: self.send_chat_message(project_id, message_entry, chat_text, chat_window)).pack(side='right')
                
                # Загружаем сообщения
                self.load_chat_messages(project_id, chat_text)
                
        finally:
            cur.close()
            conn.close()

    def send_chat_message(self, project_id, message_entry, chat_text, chat_window):
        """Отправка сообщения в чат"""
        message = message_entry.get().strip()
        if message:
            send_message(project_id, self.user.id, message)
            message_entry.delete(0, tk.END)
            self.load_chat_messages(project_id, chat_text)

    def load_chat_messages(self, project_id, chat_text):
        """Загрузка сообщений чата"""
        chat_text.config(state='normal')
        chat_text.delete(1.0, tk.END)
        
        messages = get_messages(project_id)
        for msg in messages:
            msg_id, content, sent_at, author = msg
            timestamp = sent_at.strftime("%d.%m.%Y %H:%M")
            chat_text.insert(tk.END, f"[{timestamp}] {author}: {content}\n")
        
        chat_text.config(state='disabled')
        chat_text.see(tk.END)
    
    def setup_board_tab(self):
        """Настройка вкладки доски для ученика"""
        main_frame = tk.Frame(self.tab_board, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="Доска проекта", 
                font=("Arial", 16, "bold"), bg=COLORS['background']).pack(pady=(0, 10))
        
        # Панель инструментов
        toolbar = tk.Frame(main_frame, bg=COLORS['light'])
        toolbar.pack(fill='x', pady=(0, 10))
        
        # Выбор проекта
        tk.Label(toolbar, text="Проект:", bg=COLORS['light']).pack(side='left', padx=(10, 5))
        
        self.student_board_project_var = tk.StringVar()
        self.load_student_board_projects()
        
        self.student_board_project_combo = ttk.Combobox(
            toolbar, 
            textvariable=self.student_board_project_var, 
            width=30,
            state="readonly"
        )
        self.student_board_project_combo.pack(side='left', padx=5)
        self.student_board_project_combo.bind('<<ComboboxSelected>>', lambda e: self.load_student_board_content())
        
        # Кнопка обновления
        tk.Button(toolbar, text="Обновить", bg=COLORS['primary'], fg='white',
                 command=self.load_student_board_content).pack(side='left', padx=5)
        
        # Холст для просмотра
        self.student_board_canvas = tk.Canvas(main_frame, bg='white')
        self.student_board_canvas.pack(fill='both', expand=True)
        
        # Загружаем начальное содержимое
        if hasattr(self, 'student_board_project_combo') and self.student_board_project_combo['values']:
            if len(self.student_board_project_combo['values']) > 0:
                self.student_board_project_combo.current(0)
                self.load_student_board_content()
    
    def load_student_board_projects(self):
        """Загрузка проектов для доски ученика"""
        projects = list_projects(self.user.id, 'student')
        project_list = [f"{p[0]} - {p[1]}" for p in projects]
        
        if hasattr(self, 'student_board_project_combo'):
            current_value = self.student_board_project_var.get()
            self.student_board_project_combo['values'] = project_list
            
            # Сохраняем текущий выбор если он есть
            if current_value in project_list:
                self.student_board_project_combo.set(current_value)
            elif project_list:
                self.student_board_project_combo.current(0)
                self.load_student_board_content()
    
    def get_selected_student_board_project_id(self):
        """Получение ID выбранного проекта на доске ученика"""
        selection = self.student_board_project_var.get()
        if selection:
            try:
                return int(selection.split(' - ')[0])
            except:
                return None
        return None
    
    def load_student_board_content(self):
        """Загрузка содержимого доски для ученика"""
        project_id = self.get_selected_student_board_project_id()
        if not project_id:
            self.student_board_canvas.delete("all")
            return
        
        self.student_board_canvas.delete("all")
        
        items = list_board_items(project_id)
        y_offset = 20
        
        for item in items:
            item_id, content_type, content, position_x, position_y, author_id = item
            
            # Получаем имя автора
            author_info = get_user_by_id(author_id) if author_id else None
            author_name = author_info['full_name'] if author_info else "Неизвестный"
            
            if content_type == 'text':
                display_text = f"{author_name}: {content}"
                self.student_board_canvas.create_text(
                    20, y_offset, 
                    text=display_text, 
                    anchor='nw', 
                    font=("Arial", 12), 
                    fill='black'
                )
                y_offset += 30
            elif content_type == 'link':
                display_text = f"{author_name}: {content}"
                self.student_board_canvas.create_text(
                    20, y_offset, 
                    text=display_text, 
                    anchor='nw', 
                    font=("Arial", 12, "underline"), 
                    fill='blue'
                )
                y_offset += 30
            elif content_type == 'draw':
                # Разбираем информацию о рисунке
                try:
                    if content and content.startswith('drawing:'):
                        parts = content.split(':')
                        if len(parts) >= 3:
                            color = parts[1]
                            line_width = parts[2]
                            display_text = f"{author_name}: [Рисунок - цвет: {color}, толщина: {line_width}px]"
                        else:
                            display_text = f"{author_name}: [Рисунок]"
                    else:
                        display_text = f"{author_name}: [Рисунок]"
                        
                    self.student_board_canvas.create_text(
                        20, y_offset, 
                        text=display_text, 
                        anchor='nw', 
                        font=("Arial", 10), 
                        fill='gray'
                    )
                    y_offset += 20
                except:
                    self.student_board_canvas.create_text(
                        20, y_offset, 
                        text=f"{author_name}: [Рисунок]", 
                        anchor='nw', 
                        font=("Arial", 10), 
                        fill='gray'
                    )
                    y_offset += 20
            elif content_type == 'image':
                if content:
                    filename = os.path.basename(content) if content else "неизвестный файл"
                    display_text = f"{author_name}: [Изображение: {filename}]"
                else:
                    display_text = f"{author_name}: [Изображение]"
                    
                self.student_board_canvas.create_text(
                    20, y_offset, 
                    text=display_text, 
                    anchor='nw', 
                    font=("Arial", 10), 
                    fill='gray'
                )
                y_offset += 20
    
    def setup_achievements_tab(self):
        """Настройка вкладки достижений ученика"""
        main_frame = tk.Frame(self.tab_achievements, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="Мои достижения", 
                font=("Arial", 14, "bold"), bg=COLORS['background']).pack(pady=(0, 10))
        
        # Список достижений
        self.student_achievements_list = tk.Listbox(main_frame, font=("Arial", 11))
        self.student_achievements_list.pack(fill='both', expand=True)
        
        scrollbar = tk.Scrollbar(self.student_achievements_list)
        scrollbar.pack(side='right', fill='y')
        
        self.student_achievements_list.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.student_achievements_list.yview)
        
        # Кнопка обновления
        tk.Button(main_frame, text="Обновить", bg=COLORS['info'], fg='white',
                 command=self.load_student_achievements).pack(pady=10)
        
        self.load_student_achievements()
    
    def load_student_achievements(self):
        """Загрузка достижений ученика"""
        self.student_achievements_list.delete(0, tk.END)
        
        achievements_data = list_achievements_for_student(self.user.id)
        for achievement_data in achievements_data:
            title, description, awarded_at = achievement_data
            date_str = awarded_at.strftime("%d.%m.%Y")
            self.student_achievements_list.insert(tk.END, f"{title} - {date_str}")
            
            if description:
                self.student_achievements_list.insert(tk.END, f"  {description}")
                self.student_achievements_list.insert(tk.END, "")  # Пустая строка для разделения