# utils.py
# Вспомогательные функции с анимациями

import os
import hashlib
import tkinter as tk
from tkinter import ttk
import time
from config import COLORS, ANIMATION_SPEED, HOVER_EFFECT

def hash_password(password: str) -> str:
    """Хэширование пароля"""
    try:
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    except UnicodeEncodeError:
        return hashlib.sha256(password.encode('latin-1')).hexdigest()

def ensure_dir(path):
    """Создание директории если не существует"""
    if not os.path.exists(path):
        os.makedirs(path)

def center_window(win, width=None, height=None):
    """Центрирование окна на экране"""
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    if width is None:
        width = win.winfo_width() or 800
    if height is None:
        height = win.winfo_height() or 600
    x = (sw // 2) - (width // 2)
    y = (sh // 2) - (height // 2)
    win.geometry(f"{width}x{height}+{x}+{y}")

def make_root_window(title, background_color=None):
    """Создание главного окна с современным дизайном"""
    from config import COLORS
    
    root = tk.Tk()
    root.title(title)
    
    if background_color is None:
        background_color = COLORS['background']
    
    root.configure(bg=background_color)
    
    # Современный стиль окна
    try:
        root.state("zoomed")
    except Exception:
        root.attributes("-zoomed", True)
    
    # Устанавливаем иконку (если есть)
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
    
    return root

def create_gradient_frame(parent, width, height, color1, color2, orientation='horizontal'):
    """Создание фрейма с градиентом"""
    from PIL import Image, ImageDraw
    import tempfile
    
    try:
        # Создаем изображение с градиентом
        img = Image.new('RGB', (width, height), color1)
        draw = ImageDraw.Draw(img)
        
        if orientation == 'horizontal':
            for i in range(width):
                r = int(int(color1[1:3], 16) * (1 - i/width) + int(color2[1:3], 16) * (i/width))
                g = int(int(color1[3:5], 16) * (1 - i/width) + int(color2[3:5], 16) * (i/width))
                b = int(int(color1[5:7], 16) * (1 - i/width) + int(color2[5:7], 16) * (i/width))
                color = f'#{r:02x}{g:02x}{b:02x}'
                draw.line([(i, 0), (i, height)], fill=color)
        else:
            for i in range(height):
                r = int(int(color1[1:3], 16) * (1 - i/height) + int(color2[1:3], 16) * (i/height))
                g = int(int(color1[3:5], 16) * (1 - i/height) + int(color2[3:5], 16) * (i/height))
                b = int(int(color1[5:7], 16) * (1 - i/height) + int(color2[5:7], 16) * (i/height))
                color = f'#{r:02x}{g:02x}{b:02x}'
                draw.line([(0, i), (width, i)], fill=color)
        
        # Сохраняем во временный файл
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            img.save(f.name, 'PNG')
            photo = tk.PhotoImage(file=f.name)
        
        # Создаем фрейм с фоном
        frame = tk.Frame(parent, width=width, height=height)
        label = tk.Label(frame, image=photo)
        label.image = photo  # Сохраняем ссылку
        label.pack(fill='both', expand=True)
        
        return frame
    except Exception as e:
        # Если PIL недоступен, используем простой цвет
        print(f"Градиент недоступен: {e}")
        frame = tk.Frame(parent, width=width, height=height, bg=color1)
        return frame

def create_modern_button(parent, text, command, **kwargs):
    """Создание современной кнопки с анимациями"""
    bg = kwargs.get('bg', COLORS['primary'])
    fg = kwargs.get('fg', 'white')
    width = kwargs.get('width', 10)
    height = kwargs.get('height', 1)
    font = kwargs.get('font', ("Arial", 11, "bold"))
    hover_bg = kwargs.get('hover_bg', COLORS['accent'])
    
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        font=font,
        width=width,
        height=height,
        relief='flat',
        borderwidth=0,
        cursor='hand2'
    )
    
    if HOVER_EFFECT:
        def on_enter(e):
            if not btn['state'] == 'disabled':
                btn['bg'] = hover_bg
                btn.config(relief='raised', borderwidth=1)
        
        def on_leave(e):
            if not btn['state'] == 'disabled':
                btn['bg'] = bg
                btn.config(relief='flat', borderwidth=0)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
    
    return btn

def create_card_frame(parent, **kwargs):
    """Создание карточки с тенью и анимацией"""
    bg = kwargs.get('bg', COLORS['card_bg'])
    padx = kwargs.get('padx', 10)
    pady = kwargs.get('pady', 10)
    relief = kwargs.get('relief', 'flat')
    
    card = tk.Frame(
        parent,
        bg=bg,
        relief=relief,
        borderwidth=1
    )
    
    if HOVER_EFFECT:
        def on_enter(e):
            card.config(relief='raised', borderwidth=2)
        
        def on_leave(e):
            card.config(relief='flat', borderwidth=1)
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
    
    return card

def fade_in(widget, duration=300):
    """Анимация плавного появления"""
    def fade(alpha):
        if alpha <= 1.0:
            widget.place(relx=0.5, rely=0.5, anchor='center', width=alpha)
            widget.after(10, lambda: fade(alpha + 0.05))
    
    widget.place_forget()
    fade(0.0)

def slide_in(widget, from_side='left', duration=300):
    """Анимация скольжения"""
    width = widget.winfo_width()
    height = widget.winfo_height()
    
    if from_side == 'left':
        widget.place(x=-width, y=0)
        for i in range(0, width, 10):
            widget.place(x=i, y=0)
            widget.update_idletasks()
            time.sleep(duration/1000/width*10)
    elif from_side == 'right':
        widget.place(x=widget.master.winfo_width(), y=0)
        for i in range(widget.master.winfo_width(), widget.master.winfo_width()-width, -10):
            widget.place(x=i, y=0)
            widget.update_idletasks()
            time.sleep(duration/1000/width*10)

def pulse_animation(widget, color1, color2, duration=1000):
    """Анимация пульсации"""
    def pulse(step):
        if step < 10:
            intensity = abs(5 - step) / 5
            r1, g1, b1 = [int(color1[i:i+2], 16) for i in (1, 3, 5)]
            r2, g2, b2 = [int(color2[i:i+2], 16) for i in (1, 3, 5)]
            r = int(r1 * (1-intensity) + r2 * intensity)
            g = int(g1 * (1-intensity) + g2 * intensity)
            b = int(b1 * (1-intensity) + b2 * intensity)
            color = f'#{r:02x}{g:02x}{b:02x}'
            widget.config(bg=color)
            widget.after(int(duration/20), lambda: pulse(step + 1))
        else:
            widget.config(bg=color1)
    
    pulse(0)

def create_loading_indicator(parent, text="Загрузка..."):
    """Создание индикатора загрузки"""
    frame = tk.Frame(parent, bg=COLORS['background'])
    
    # Анимированные точки
    dots = []
    for i in range(3):
        dot = tk.Label(frame, text="●", font=("Arial", 16), 
                      bg=COLORS['background'], fg=COLORS['primary'])
        dot.pack(side='left', padx=2)
        dots.append(dot)
    
    label = tk.Label(frame, text=text, font=("Arial", 10), 
                    bg=COLORS['background'], fg=COLORS['text_secondary'])
    label.pack(side='left', padx=5)
    
    def animate_dots(step):
        for i, dot in enumerate(dots):
            phase = (step + i) % 3
            if phase == 0:
                dot.config(fg=COLORS['primary'])
            elif phase == 1:
                dot.config(fg=COLORS['accent'])
            else:
                dot.config(fg=COLORS['secondary'])
        
        frame.after(300, lambda: animate_dots(step + 1))
    
    animate_dots(0)
    return frame

def set_modern_style():
    """Установка современного стиля для ttk"""
    style = ttk.Style()
    
    # Современная тема
    style.theme_use('clam')
    
    # Настраиваем стиль кнопок
    style.configure('Modern.TButton',
        background=COLORS['primary'],
        foreground='white',
        borderwidth=0,
        focusthickness=3,
        focuscolor='none',
        font=('Arial', 11, 'bold'),
        padding=10
    )
    
    style.map('Modern.TButton',
        background=[('active', COLORS['accent']), ('disabled', COLORS['border'])],
        foreground=[('disabled', COLORS['text_secondary'])]
    )
    
    # Стиль для комбобоксов
    style.configure('Modern.TCombobox',
        fieldbackground=COLORS['card_bg'],
        background=COLORS['card_bg'],
        borderwidth=1,
        relief='flat'
    )
    
    # Стиль для Treeview
    style.configure('Modern.Treeview',
        background=COLORS['card_bg'],
        fieldbackground=COLORS['card_bg'],
        borderwidth=0,
        relief='flat',
        rowheight=25
    )
    
    style.configure('Modern.Treeview.Heading',
        background=COLORS['primary'],
        foreground='white',
        borderwidth=0,
        relief='flat',
        font=('Arial', 10, 'bold')
    )
    
    # Стиль для Notebook
    style.configure('Modern.TNotebook',
        background=COLORS['background'],
        borderwidth=0
    )
    
    style.configure('Modern.TNotebook.Tab',
        background=COLORS['light'],
        foreground=COLORS['text_primary'],
        padding=[15, 5],
        font=('Arial', 10, 'bold')
    )
    
    style.map('Modern.TNotebook.Tab',
        background=[('selected', COLORS['primary']), ('active', COLORS['hover'])],
        foreground=[('selected', 'white')]
    )
    
    return style