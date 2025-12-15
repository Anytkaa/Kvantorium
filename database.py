# database.py
# Функции работы с базой данных

import psycopg2
import traceback
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
from utils import hash_password

def connect_db():
    """Подключение к базе данных"""
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
            client_encoding='UTF8'
        )
        return conn
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")
        raise

# Инициализация БД
def init_db():
    """Инициализация базы данных и таблиц"""
    print("Инициализация базы данных...")
    
    # Сначала подключаемся к серверу PostgreSQL
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
            client_encoding='UTF8'
        )
        conn.autocommit = True
        cur = conn.cursor()
        
        # Проверяем, существует ли наша база данных
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
        exists = cur.fetchone()
        
        if not exists:
            print(f"Создаю базу данных '{DB_NAME}'...")
            cur.execute(f"CREATE DATABASE {DB_NAME} ENCODING 'UTF8'")
            print(f"База данных '{DB_NAME}' успешно создана.")
        
        cur.close()
        conn.close()
        
    except psycopg2.Error as e:
        print(f"Ошибка при создании базы данных: {e}")
        return False
    
    # Создаем таблицы
    try:
        conn = connect_db()
        cur = conn.cursor()
        
        # Таблица пользователей
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            login VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(128) NOT NULL,
            full_name VARCHAR(200),
            role VARCHAR(20) CHECK (role IN ('student','teacher','admin')) NOT NULL
        );
        """)
        
        # Таблица проектов
        cur.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id SERIAL PRIMARY KEY,
            name VARCHAR(200) NOT NULL,
            description TEXT,
            start_date DATE,
            end_date DATE,
            teacher_id INTEGER REFERENCES users(id)
        );
        """)
        
        # Таблица команд
        cur.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id SERIAL PRIMARY KEY,
            name VARCHAR(200),
            project_id INTEGER REFERENCES projects(id)
        );
        """)
        
        # Таблица участников команды
        cur.execute("""
        CREATE TABLE IF NOT EXISTS team_members (
            id SERIAL PRIMARY KEY,
            team_id INTEGER REFERENCES teams(id) ON DELETE CASCADE,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE
        );
        """)
        
        # Таблица задач
        cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            description TEXT,
            status VARCHAR(30) CHECK (status IN ('new','in_progress','done','rework')) DEFAULT 'new',
            due_date DATE,
            project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
            executor_id INTEGER REFERENCES users(id)
        );
        """)
        
        # Таблица вложений
        cur.execute("""
        CREATE TABLE IF NOT EXISTS attachments (
            id SERIAL PRIMARY KEY,
            file_path TEXT NOT NULL,
            file_name VARCHAR(255),
            task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE
        );
        """)
        
        # Таблица сообщений
        cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id SERIAL PRIMARY KEY,
            content TEXT NOT NULL,
            sent_at TIMESTAMP NOT NULL DEFAULT NOW(),
            project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
            author_id INTEGER REFERENCES users(id)
        );
        """)
        
        # Таблица элементов доски
        cur.execute("""
        CREATE TABLE IF NOT EXISTS board_items (
            id SERIAL PRIMARY KEY,
            content_type VARCHAR(20) CHECK (content_type IN ('text','link','image','draw')) NOT NULL,
            content TEXT,
            position_x INT,
            position_y INT,
            project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
            author_id INTEGER REFERENCES users(id)
        );
        """)
        
        # Таблица достижений
        cur.execute("""
        CREATE TABLE IF NOT EXISTS achievements (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            description TEXT,
            teacher_id INTEGER REFERENCES users(id)
        );
        """)
        
        # Таблица достижений учеников
        cur.execute("""
        CREATE TABLE IF NOT EXISTS student_achievements (
            id SERIAL PRIMARY KEY,
            student_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            achievement_id INTEGER REFERENCES achievements(id) ON DELETE CASCADE,
            awarded_at TIMESTAMP NOT NULL DEFAULT NOW()
        );
        """)
        
        # Создаем администратора по умолчанию
        cur.execute("SELECT id FROM users WHERE login = 'admin' LIMIT 1;")
        if not cur.fetchone():
            admin_password = hash_password('admin123')
            cur.execute("""
                INSERT INTO users (login, password_hash, full_name, role) 
                VALUES (%s, %s, %s, %s)
            """, ('admin', admin_password, 'Администратор Системы', 'admin'))
            print("Создан пользователь по умолчанию: admin/admin123")
        
        conn.commit()
        cur.close()
        conn.close()
        
        print("База данных инициализирована успешно!")
        return True
        
    except Exception as e:
        print(f"Ошибка при создании таблиц: {e}")
        traceback.print_exc()
        return False

# Функции для работы с пользователями
def create_user(login, password, full_name, role):
    """Создание пользователя"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO users (login, password_hash, full_name, role) 
            VALUES (%s, %s, %s, %s) 
            RETURNING id
        """, (login, hash_password(password), full_name, role))
        uid = cur.fetchone()[0]
        conn.commit()
        return uid
    finally:
        cur.close()
        conn.close()

def authenticate(login, password):
    """Аутентификация пользователя"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, login, password_hash, full_name, role 
            FROM users 
            WHERE login = %s
        """, (login,))
        user = cur.fetchone()
        
        if user and hash_password(password) == user[2]:
            return {
                'id': user[0],
                'login': user[1],
                'full_name': user[3],
                'role': user[4]
            }
        return None
    finally:
        cur.close()
        conn.close()

def get_user_by_id(user_id):
    """Получение пользователя по ID"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, login, full_name, role 
            FROM users 
            WHERE id = %s
        """, (user_id,))
        user = cur.fetchone()
        if user:
            return {
                'id': user[0],
                'login': user[1],
                'full_name': user[2],
                'role': user[3]
            }
        return None
    finally:
        cur.close()
        conn.close()

def get_all_users_by_role(role=None):
    """Получение всех пользователей по роли"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        if role:
            cur.execute("""
                SELECT id, full_name, login 
                FROM users 
                WHERE role = %s
                ORDER BY full_name
            """, (role,))
        else:
            cur.execute("""
                SELECT id, full_name, login, role 
                FROM users 
                ORDER BY role, full_name
            """)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# Функции для работы с проектами
def create_project(name, description, teacher_id=None):
    """Создание проекта"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO projects (name, description, teacher_id) 
            VALUES (%s, %s, %s) 
            RETURNING id
        """, (name, description, teacher_id))
        pid = cur.fetchone()[0]
        
        # Создаем команду для проекта
        cur.execute("""
            INSERT INTO teams (name, project_id) 
            VALUES (%s, %s) 
            RETURNING id
        """, (f"Команда проекта {pid}", pid))
        
        conn.commit()
        return pid
    finally:
        cur.close()
        conn.close()

def update_project(pid, **kwargs):
    """Обновление проекта"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        fields = []
        values = []
        for k, v in kwargs.items():
            if v is not None:
                fields.append(f"{k} = %s")
                values.append(v)
        
        if fields:
            values.append(pid)
            query = f"UPDATE projects SET {', '.join(fields)} WHERE id = %s"
            cur.execute(query, tuple(values))
            conn.commit()
            return True
        return False
    finally:
        cur.close()
        conn.close()

def delete_project(pid):
    """Удаление проекта"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM projects WHERE id = %s", (pid,))
        conn.commit()
    finally:
        cur.close()
        conn.close()

def list_projects(user_id=None, role=None):
    """Список проектов"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        if role == 'teacher':
            cur.execute("""
                SELECT p.id, p.name, p.description, u.full_name 
                FROM projects p
                LEFT JOIN users u ON p.teacher_id = u.id
                WHERE p.teacher_id = %s
                ORDER BY p.id
            """, (user_id,))
        elif role == 'student':
            cur.execute("""
                SELECT DISTINCT p.id, p.name, p.description, u.full_name 
                FROM projects p
                JOIN teams t ON t.project_id = p.id
                JOIN team_members tm ON tm.team_id = t.id
                LEFT JOIN users u ON p.teacher_id = u.id
                WHERE tm.user_id = %s
            """, (user_id,))
        else:  # admin или все проекты
            cur.execute("""
                SELECT p.id, p.name, p.description, u.full_name 
                FROM projects p
                LEFT JOIN users u ON p.teacher_id = u.id
            """)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def get_team_id_by_project(project_id):
    """Получение ID команды проекта"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id 
            FROM teams 
            WHERE project_id = %s 
            LIMIT 1
        """, (project_id,))
        result = cur.fetchone()
        return result[0] if result else None
    finally:
        cur.close()
        conn.close()

# Функции для работы с командами
def create_team(name, project_id):
    """Создание команды"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO teams (name, project_id) 
            VALUES (%s, %s) 
            RETURNING id
        """, (name, project_id))
        tid = cur.fetchone()[0]
        conn.commit()
        return tid
    finally:
        cur.close()
        conn.close()

def add_user_to_team(team_id, user_id):
    """Добавление пользователя в команду"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO team_members (team_id, user_id) 
            VALUES (%s, %s)
        """, (team_id, user_id))
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_projects_with_teams_for_student(student_id):
    """Получение проектов ученика с информацией о команде"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT 
                p.id, 
                p.name, 
                p.description,
                u_teacher.full_name as teacher_name,
                t.id as team_id,
                STRING_AGG(DISTINCT u_member.full_name, ', ') as team_members
            FROM projects p
            JOIN teams t ON t.project_id = p.id
            JOIN team_members tm ON tm.team_id = t.id
            LEFT JOIN users u_teacher ON p.teacher_id = u_teacher.id
            LEFT JOIN team_members tm2 ON tm2.team_id = t.id
            LEFT JOIN users u_member ON tm2.user_id = u_member.id
            WHERE tm.user_id = %s
            GROUP BY p.id, p.name, p.description, u_teacher.full_name, t.id
            ORDER BY p.id
        """, (student_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def get_team_members_by_project(project_id):
    """Получение участников команды по проекту с детальной информацией"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT 
                u.id, 
                u.full_name, 
                u.role,
                u.login,
                CASE 
                    WHEN p.teacher_id = u.id THEN 'Руководитель'
                    ELSE 'Участник'
                END as role_in_project
            FROM users u
            JOIN team_members tm ON tm.user_id = u.id
            JOIN teams t ON t.id = tm.team_id
            JOIN projects p ON p.id = t.project_id
            WHERE t.project_id = %s
            ORDER BY 
                CASE 
                    WHEN p.teacher_id = u.id THEN 1
                    ELSE 2
                END,
                u.full_name
        """, (project_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# Функции для работы с задачами
def create_task(title, description, project_id, executor_id=None, due_date=None, status='new'):
    """Создание задачи"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO tasks (title, description, project_id, executor_id, due_date, status) 
            VALUES (%s, %s, %s, %s, %s, %s) 
            RETURNING id
        """, (title, description, project_id, executor_id, due_date, status))
        tid = cur.fetchone()[0]
        conn.commit()
        return tid
    finally:
        cur.close()
        conn.close()

def update_task(tid, **kwargs):
    """Обновление задачи"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        fields = []
        values = []
        for k, v in kwargs.items():
            if v is not None:
                fields.append(f"{k} = %s")
                values.append(v)
        
        if fields:
            values.append(tid)
            query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = %s"
            cur.execute(query, tuple(values))
            conn.commit()
            return True
        return False
    finally:
        cur.close()
        conn.close()

def delete_task(tid):
    """Удаление задачи"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM tasks WHERE id = %s", (tid,))
        conn.commit()
    finally:
        cur.close()
        conn.close()

def list_tasks(project_id=None, executor_id=None, status=None):
    """Список задач"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        query = """
            SELECT t.id, t.title, t.description, t.status, t.due_date, 
                   t.executor_id, t.project_id, p.name as project_name,
                   u.full_name as executor_name
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            LEFT JOIN users u ON t.executor_id = u.id
            WHERE 1=1
        """
        params = []
        
        if project_id:
            query += " AND t.project_id = %s"
            params.append(project_id)
        
        if executor_id:
            query += " AND t.executor_id = %s"
            params.append(executor_id)
        
        if status:
            query += " AND t.status = %s"
            params.append(status)
        
        query += " ORDER BY t.id"
        cur.execute(query, tuple(params))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def get_tasks_by_project_with_status(project_id):
    """Получение задач по проекту с группировкой по статусу"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT 
                status,
                COUNT(*) as count,
                STRING_AGG(title, ', ') as task_titles
            FROM tasks 
            WHERE project_id = %s 
            GROUP BY status
            ORDER BY 
                CASE status 
                    WHEN 'new' THEN 1
                    WHEN 'in_progress' THEN 2
                    WHEN 'rework' THEN 3
                    WHEN 'done' THEN 4
                END
        """, (project_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# Функции для работы с вложениями
def add_attachment(task_id, file_path):
    """Добавление вложения к задаче"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        import os
        fname = os.path.basename(file_path)
        cur.execute("""
            INSERT INTO attachments (file_path, file_name, task_id) 
            VALUES (%s, %s, %s) 
            RETURNING id
        """, (file_path, fname, task_id))
        aid = cur.fetchone()[0]
        conn.commit()
        return aid
    finally:
        cur.close()
        conn.close()

def list_attachments(task_id):
    """Список вложений задачи"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, file_name, file_path 
            FROM attachments 
            WHERE task_id = %s
        """, (task_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# Функции для работы с сообщениями
def send_message(project_id, author_id, content):
    """Отправка сообщения в чат"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO messages (project_id, author_id, content) 
            VALUES (%s, %s, %s)
        """, (project_id, author_id, content))
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_messages(project_id):
    """Получение сообщений проекта"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT m.id, m.content, m.sent_at, u.full_name 
            FROM messages m
            LEFT JOIN users u ON m.author_id = u.id
            WHERE m.project_id = %s
            ORDER BY m.sent_at
        """, (project_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# Функции для работы с доской
def add_board_item(project_id, content_type, content, x=10, y=10, author_id=None):
    """Добавление элемента на доску"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO board_items (project_id, content_type, content, position_x, position_y, author_id) 
            VALUES (%s, %s, %s, %s, %s, %s) 
            RETURNING id
        """, (project_id, content_type, content, x, y, author_id))
        bid = cur.fetchone()[0]
        conn.commit()
        return bid
    finally:
        cur.close()
        conn.close()

def list_board_items(project_id):
    """Список элементов доски"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, content_type, content, position_x, position_y, author_id 
            FROM board_items 
            WHERE project_id = %s
        """, (project_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def clear_board(project_id):
    """Очистка доски"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM board_items WHERE project_id = %s", (project_id,))
        conn.commit()
    finally:
        cur.close()
        conn.close()

# Функции для работы с достижениями
def create_achievement(title, description, teacher_id):
    """Создание достижения"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO achievements (title, description, teacher_id) 
            VALUES (%s, %s, %s) 
            RETURNING id
        """, (title, description, teacher_id))
        aid = cur.fetchone()[0]
        conn.commit()
        return aid
    finally:
        cur.close()
        conn.close()

def assign_achievement(student_id, achievement_id):
    """Назначение достижения ученику"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO student_achievements (student_id, achievement_id) 
            VALUES (%s, %s)
        """, (student_id, achievement_id))
        conn.commit()
    finally:
        cur.close()
        conn.close()

def list_achievements_for_student(student_id):
    """Список достижений ученика"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT a.title, a.description, sa.awarded_at 
            FROM student_achievements sa
            JOIN achievements a ON sa.achievement_id = a.id
            WHERE sa.student_id = %s
            ORDER BY sa.awarded_at DESC
        """, (student_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def get_project_team_members(project_id):
    """Получение участников команды проекта (учеников)"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT u.id, u.full_name, u.role
            FROM users u
            JOIN team_members tm ON tm.user_id = u.id
            JOIN teams t ON t.id = tm.team_id
            WHERE t.project_id = %s AND u.role = 'student'
            ORDER BY u.full_name
        """, (project_id,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

# Функции для аналитики
def get_tasks_by_day():
    """Статистика задач по дням за последнюю неделю"""
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT 
                DATE_TRUNC('day', t.due_date) as day,
                COUNT(*) as total_tasks,
                SUM(CASE WHEN t.status = 'done' THEN 1 ELSE 0 END) as completed_tasks
            FROM tasks t
            WHERE t.due_date >= CURRENT_DATE - INTERVAL '7 days'
            GROUP BY DATE_TRUNC('day', t.due_date)
            ORDER BY day
        """)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()