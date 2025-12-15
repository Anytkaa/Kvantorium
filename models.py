# models.py
# Классы моделей данных

class User:
    """Модель пользователя"""
    def __init__(self, id=None, login='', password_hash='', full_name='', role='student'):
        self.id = id
        self.login = login
        self.password_hash = password_hash
        self.full_name = full_name
        self.role = role
    
    def to_dict(self):
        """Преобразование в словарь"""
        return {
            'id': self.id,
            'login': self.login,
            'full_name': self.full_name,
            'role': self.role
        }
    
    @classmethod
    def from_db_row(cls, row):
        """Создание из строки БД"""
        if len(row) >= 5:
            return cls(id=row[0], login=row[1], password_hash=row[2], 
                      full_name=row[3], role=row[4])
        elif len(row) >= 4:
            return cls(id=row[0], login=row[1], full_name=row[2], role=row[3])
        return cls()


class Project:
    """Модель проекта"""
    def __init__(self, id=None, name='', description='', start_date=None, 
                 end_date=None, teacher_id=None, teacher_name=''):
        self.id = id
        self.name = name
        self.description = description
        self.start_date = start_date
        self.end_date = end_date
        self.teacher_id = teacher_id
        self.teacher_name = teacher_name
    
    @classmethod
    def from_db_row(cls, row):
        """Создание из строки БД"""
        if len(row) >= 4:
            return cls(id=row[0], name=row[1], description=row[2], 
                      teacher_name=row[3] if len(row) > 3 else '')
        return cls()


class Task:
    """Модель задачи"""
    def __init__(self, id=None, title='', description='', status='new', 
                 due_date=None, project_id=None, executor_id=None, 
                 executor_name='', project_name=''):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.due_date = due_date
        self.project_id = project_id
        self.executor_id = executor_id
        self.executor_name = executor_name
        self.project_name = project_name
    
    @classmethod
    def from_db_row(cls, row):
        """Создание из строки БД"""
        if len(row) >= 9:
            return cls(
                id=row[0], title=row[1], description=row[2], status=row[3],
                due_date=row[4], executor_id=row[5], project_id=row[6],
                project_name=row[7], executor_name=row[8]
            )
        return cls()


class Team:
    """Модель команды"""
    def __init__(self, id=None, name='', project_id=None):
        self.id = id
        self.name = name
        self.project_id = project_id


class TeamMember:
    """Модель участника команды"""
    def __init__(self, id=None, team_id=None, user_id=None):
        self.id = id
        self.team_id = team_id
        self.user_id = user_id


class Attachment:
    """Модель вложения"""
    def __init__(self, id=None, file_path='', file_name='', task_id=None):
        self.id = id
        self.file_path = file_path
        self.file_name = file_name
        self.task_id = task_id


class Message:
    """Модель сообщения"""
    def __init__(self, id=None, content='', sent_at=None, project_id=None, 
                 author_id=None, author_name=''):
        self.id = id
        self.content = content
        self.sent_at = sent_at
        self.project_id = project_id
        self.author_id = author_id
        self.author_name = author_name


class BoardItem:
    """Модель элемента доски"""
    def __init__(self, id=None, content_type='', content='', position_x=0, 
                 position_y=0, project_id=None, author_id=None):
        self.id = id
        self.content_type = content_type
        self.content = content
        self.position_x = position_x
        self.position_y = position_y
        self.project_id = project_id
        self.author_id = author_id


class Achievement:
    """Модель достижения"""
    def __init__(self, id=None, title='', description='', teacher_id=None):
        self.id = id
        self.title = title
        self.description = description
        self.teacher_id = teacher_id


class StudentAchievement:
    """Модель достижения ученика"""
    def __init__(self, id=None, student_id=None, achievement_id=None, awarded_at=None):
        self.id = id
        self.student_id = student_id
        self.achievement_id = achievement_id
        self.awarded_at = awarded_at