import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import json
import os
import datetime
import calendar
from typing import List, Dict, Optional


# ==================== Модели данных ====================
class User:
    def __init__(self, username: str, email: str, password: str,
                 calorie_limit: int, diet_type: str):
        self.username = username
        self.email = email
        self.password = password
        self.calorie_limit = calorie_limit
        self.diet_type = diet_type
        self.history = []
        self.streak = 0
        self.last_checkin_date = None
        self.checkins = []
        self.news_posts = []


# ==================== Хранилище данных ====================
DATA_DIR = "app_data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
NEWS_FILE = os.path.join(DATA_DIR, "news.json")
QUIZZES_FILE = os.path.join(DATA_DIR, "quizzes.json")
DIET_PLANS_FILE = os.path.join(DATA_DIR, "diet_plans.json")


def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_json(filepath, default):
    ensure_data_dir()
    if not os.path.exists(filepath):
        return default
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return default


def save_json(filepath, data):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ==================== Глобальные переменные ====================
current_user: Optional[User] = None
users: Dict[str, User] = {}
news_posts: List[Dict] = []


# ==================== Загрузка/сохранение ====================
def load_users():
    global users
    data = load_json(USERS_FILE, {})
    for username, info in data.items():
        user = User(username, info['email'], info['password'],
                    info['calorie_limit'], info['diet_type'])
        user.history = info.get('history', [])
        user.streak = info.get('streak', 0)
        user.last_checkin_date = info.get('last_checkin_date')
        user.checkins = info.get('checkins', [])
        user.news_posts = info.get('news_posts', [])
        users[username] = user


def save_users():
    data = {}
    for username, user in users.items():
        data[username] = {
            'email': user.email,
            'password': user.password,
            'calorie_limit': user.calorie_limit,
            'diet_type': user.diet_type,
            'history': user.history,
            'streak': user.streak,
            'last_checkin_date': user.last_checkin_date,
            'checkins': user.checkins,
            'news_posts': user.news_posts
        }
    save_json(USERS_FILE, data)


def load_news():
    global news_posts
    news_posts = load_json(NEWS_FILE, [])


def save_news():
    save_json(NEWS_FILE, news_posts)


def load_quizzes():
    return load_json(QUIZZES_FILE, [
        {"question": "Какой продукт является источником полезных жиров?",
         "options": ["Сливочное масло", "Авокадо", "Белый хлеб", "Сахар"],
         "correct": 1},
        {"question": "Сколько воды рекомендуется выпивать в день?",
         "options": ["1 литр", "2 литра", "5 литров", "0.5 литра"],
         "correct": 1},
        {"question": "Какой продукт богат белком?",
         "options": ["Куриная грудка", "Картофель", "Яблоко", "Рис"],
         "correct": 0}
    ])


def load_diet_plans():
    return load_json(DIET_PLANS_FILE, {
        'low_cal': ["Овсянка с ягодами (300 ккал)", "Куриная грудка с овощами (400 ккал)",
                    "Рыба на пару с рисом (450 ккал)"],
        'gluten_free': ["Безглютеновые хлебцы с авокадо (250 ккал)", "Курица с киноа (400 ккал)",
                        "Овощное рагу (300 ккал)"],
        'vegetarian': ["Тофу с овощами (350 ккал)", "Чечевичный суп (280 ккал)",
                       "Гречка с грибами (320 ккал)"],
        'religious': ["Постный борщ (200 ккал)", "Рыба запечённая (350 ккал)",
                      "Овощное рагу (300 ккал)"]
    })


# ==================== Вспомогательные функции ====================
def get_today_calories(user):
    today = datetime.date.today().isoformat()
    for entry in user.history:
        if entry['date'] == today:
            return sum(m['calories'] for m in entry['meals'])
    return 0


def update_streak(user):
    today = datetime.date.today().isoformat()
    total = get_today_calories(user)
    if total <= user.calorie_limit:
        user.streak += 1
    else:
        user.streak = 0
    save_users()


# ==================== Стандартные блюда для автодополнения ====================
STANDARD_MEALS = [
    "яичница", "омлет", "яйцо варёное", "овсянка", "гречка", "рис",
    "куриная грудка", "курица запечённая", "рыба", "рыба на пару",
    "салат", "суп", "борщ", "паста", "пицца", "бутерброд",
    "творог", "кефир", "молоко", "йогурт", "яблоко", "банан",
    "орехи", "хлеб", "картофель", "овощи тушёные", "фрукты"
]


# ==================== GUI приложения ====================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🍏 WeightLoss Helper")
        self.geometry("900x700")
        self.resizable(True, True)
        self.minsize(800, 600)

        load_users()
        load_news()

        self.login_frame = LoginFrame(self, self.login_success)
        self.login_frame.pack(fill="both", expand=True)

        self.main_frame = MainFrame(self, self.logout)
        self.main_frame.pack(fill="both", expand=True)
        self.main_frame.pack_forget()

    def login_success(self, user):
        global current_user
        current_user = user
        self.login_frame.pack_forget()
        self.main_frame.update_for_user(user)
        self.main_frame.pack(fill="both", expand=True)

    def logout(self):
        global current_user
        current_user = None
        self.main_frame.pack_forget()
        self.login_frame.clear_entries()
        self.login_frame.pack(fill="both", expand=True)


class LoginFrame(tk.Frame):
    def __init__(self, master, on_login):
        super().__init__(master)
        self.on_login = on_login
        self.diet_buttons = {}
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="🍏 WeightLoss Helper", font=("Arial", 20, "bold")).pack(pady=20)
        tk.Label(self, text="Ваш персональный помощник для ЗОЖ", font=("Arial", 12)).pack(pady=5)

        # === Форма входа ===
        login_frame = tk.LabelFrame(self, text="🔐 Вход", padx=10, pady=10)
        login_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(login_frame, text="Ник:").pack(anchor="w")
        self.login_username = tk.Entry(login_frame, width=40)
        self.login_username.pack(pady=5)

        tk.Label(login_frame, text="Пароль:").pack(anchor="w")
        self.login_password = tk.Entry(login_frame, show="*", width=40)
        self.login_password.pack(pady=5)

        tk.Button(login_frame, text="Войти", command=self.login,
                  bg="#28a745", fg="white", width=20).pack(pady=10)

        # === Форма регистрации ===
        reg_frame = tk.LabelFrame(self, text="📝 Регистрация", padx=10, pady=10)
        reg_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(reg_frame, text="Ник:").pack(anchor="w")
        self.reg_username = tk.Entry(reg_frame, width=40)
        self.reg_username.pack(pady=5)

        tk.Label(reg_frame, text="Email:").pack(anchor="w")
        self.reg_email = tk.Entry(reg_frame, width=40)
        self.reg_email.pack(pady=5)

        tk.Label(reg_frame, text="Пароль:").pack(anchor="w")
        self.reg_password = tk.Entry(reg_frame, show="*", width=40)
        self.reg_password.pack(pady=5)

        tk.Label(reg_frame, text="Дневная норма калорий:").pack(anchor="w")
        self.reg_cal_limit = tk.Entry(reg_frame, width=40)
        self.reg_cal_limit.pack(pady=5)

        tk.Label(reg_frame, text="Тип диеты:").pack(anchor="w", pady=(10, 5))
        self.diet_var = tk.StringVar(value="low_cal")
        diet_frame = tk.Frame(reg_frame)
        diet_frame.pack()

        self.diet_buttons = {}

        def on_diet_select():
            for btn in self.diet_buttons.values():
                btn.config(bg="SystemButtonFace")
            selected = self.diet_var.get()
            if selected in self.diet_buttons:
                self.diet_buttons[selected].config(bg="#d4edda")

        diets = [
            ("🥗 Низкокалорийная", "low_cal"),
            ("🌾 Безглютеновая", "gluten_free"),
            ("🥬 Вегетарианская", "vegetarian"),
            ("🙏 Религиозная", "religious")
        ]

        for text, value in diets:
            btn = tk.Radiobutton(diet_frame, text=text, variable=self.diet_var,
                                 value=value, command=on_diet_select,
                                 indicatoron=False, width=18, anchor="w",
                                 relief="raised", bd=2)
            btn.pack(side="left", padx=5, pady=5)
            self.diet_buttons[value] = btn

        on_diet_select()

        tk.Button(reg_frame, text="Зарегистрироваться", command=self.register,
                  bg="#007bff", fg="white", width=20).pack(pady=10)

    def login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()
        if username in users and users[username].password == password:
            self.on_login(users[username])
        else:
            messagebox.showerror("❌ Ошибка", "Неверный ник или пароль")

    def register(self):
        username = self.reg_username.get().strip()
        email = self.reg_email.get().strip()
        password = self.reg_password.get().strip()
        try:
            cal_limit = int(self.reg_cal_limit.get().strip())
            if cal_limit < 500 or cal_limit > 5000:
                raise ValueError()
        except:
            messagebox.showerror("❌ Ошибка", "Введите корректное число калорий (500-5000)")
            return
        if username in users:
            messagebox.showerror("❌ Ошибка", "Пользователь уже существует")
            return
        diet_type = self.diet_var.get()
        user = User(username, email, password, cal_limit, diet_type)
        users[username] = user
        save_users()
        messagebox.showinfo("✅ Успех", "Регистрация завершена. Теперь войдите.")
        self.clear_entries()

    def clear_entries(self):
        for entry in [self.login_username, self.login_password,
                      self.reg_username, self.reg_email,
                      self.reg_password, self.reg_cal_limit]:
            entry.delete(0, tk.END)
        self.diet_var.set("low_cal")
        for btn in self.diet_buttons.values():
            btn.config(bg="SystemButtonFace")
        if "low_cal" in self.diet_buttons:
            self.diet_buttons["low_cal"].config(bg="#d4edda")


class MainFrame(tk.Frame):
    def __init__(self, master, logout_callback):
        super().__init__(master)
        self.logout_callback = logout_callback
        self.current_user = None
        self.create_widgets()

    def create_widgets(self):
        self.top_frame = tk.Frame(self)
        self.top_frame.pack(fill="x", padx=10, pady=10)

        self.user_label = tk.Label(self.top_frame, text="", font=("Arial", 12, "bold"))
        self.user_label.pack(side="left")

        self.logout_btn = tk.Button(self.top_frame, text="🚪 Выйти", command=self.logout,
                                    bg="#dc3545", fg="white")
        self.logout_btn.pack(side="right")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.calorie_frame = CalorieFrame(self.notebook, self)
        self.checkin_frame = CheckinFrame(self.notebook, self)
        self.streak_frame = StreakFrame(self.notebook, self)
        self.share_frame = ShareFrame(self.notebook, self)
        self.quiz_frame = QuizFrame(self.notebook)
        self.diet_frame = DietFrame(self.notebook, self)
        self.news_frame = NewsFrame(self.notebook, self)
        self.settings_frame = SettingsFrame(self.notebook, self)

        self.notebook.add(self.calorie_frame, text="📊 Калории")
        self.notebook.add(self.checkin_frame, text="📋 Опрос")
        self.notebook.add(self.streak_frame, text="🔥 Streak")
        self.notebook.add(self.share_frame, text="📤 Поделиться")
        self.notebook.add(self.quiz_frame, text="🧠 Тесты")
        self.notebook.add(self.diet_frame, text="🍽️ Рационы")
        self.notebook.add(self.news_frame, text="📰 Новости")
        self.notebook.add(self.settings_frame, text="⚙️ Настройки")

    def update_for_user(self, user):
        self.current_user = user
        diet_names = {
            'low_cal': '🥗 Низкокалорийная',
            'gluten_free': '🌾 Безглютеновая',
            'vegetarian': '🥬 Вегетарианская',
            'religious': '🙏 Религиозная'
        }
        self.user_label.config(
            text=f"👤 {user.username} | 🎯 {user.calorie_limit} ккал | {diet_names.get(user.diet_type, user.diet_type)}"
        )
        for frame in [self.calorie_frame, self.checkin_frame, self.streak_frame,
                      self.share_frame, self.diet_frame, self.news_frame, self.settings_frame]:
            frame.update_for_user(user)

    def logout(self):
        self.logout_callback()


class CalorieFrame(tk.Frame):
    def __init__(self, parent, main_frame):
        super().__init__(parent)
        self.main_frame = main_frame
        self.user = None
        self.meal_history = []
        self.suggestions_listbox = None
        self.create_widgets()

    def create_widgets(self):
        self.info_label = tk.Label(self, text="", font=("Arial", 14, "bold"))
        self.info_label.pack(pady=15)

        form_frame = tk.LabelFrame(self, text="➕ Добавить приём пищи", padx=10, pady=10)
        form_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(form_frame, text="Название блюда:").pack(anchor="w")
        self.meal_name = tk.Entry(form_frame, width=50)
        self.meal_name.pack(pady=5)
        self.meal_name.bind("<KeyRelease>", self.on_meal_typing)

        self.suggestions_frame = tk.Frame(form_frame)
        self.suggestions_frame.pack()
        self.suggestions_listbox = tk.Listbox(self.suggestions_frame, height=5, width=50)
        self.suggestions_listbox.pack()
        self.suggestions_listbox.bind("<<ListboxSelect>>", self.on_suggestion_select)
        self.suggestions_frame.pack_forget()

        tk.Label(form_frame, text="Калорийность (ккал):").pack(anchor="w", pady=(10, 0))
        self.meal_cal = tk.Entry(form_frame, width=50)
        self.meal_cal.pack(pady=5)

        tk.Button(form_frame, text="Добавить", command=self.add_meal,
                  bg="#28a745", fg="white", width=20).pack(pady=10)

        list_frame = tk.LabelFrame(self, text="📜 Приёмы пищи за сегодня", padx=10, pady=10)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.meals_list = scrolledtext.ScrolledText(list_frame, height=10, width=60)
        self.meals_list.pack(fill="both", expand=True)

    def update_for_user(self, user):
        self.user = user
        if user:
            for entry in user.history:
                for m in entry.get('meals', []):
                    if m['name'] not in self.meal_history:
                        self.meal_history.append(m['name'])
        self.update_display()

    def update_display(self):
        if not self.user:
            return
        today = datetime.date.today().isoformat()
        total = 0
        meals_text = ""

        for entry in self.user.history:
            if entry['date'] == today:
                for i, m in enumerate(entry['meals'], 1):
                    meals_text += f"{i}. {m['name']}: {m['calories']} ккал\n"
                    total += m['calories']
                break

        self.meals_list.delete("1.0", tk.END)
        self.meals_list.insert("1.0", meals_text if meals_text else "Нет записей за сегодня")

        limit = self.user.calorie_limit
        status_text = f"📊 Калорий сегодня: {total} / {limit}"
        color = "black"

        if total < limit * 0.7:
            status_text += "\n⚠️ ВНИМАНИЕ: Вы съели слишком мало!"
            color = "red"
        elif total > limit:
            status_text += "\n⚠️ Превышена дневная норма!"
            color = "red"
        else:
            color = "green"

        self.info_label.config(text=status_text, fg=color)

    def on_meal_typing(self, event):
        text = self.meal_name.get().strip().lower()
        self.suggestions_listbox.delete(0, tk.END)

        if len(text) >= 2:
            matches = [m for m in self.meal_history if text in m.lower()]
            for meal in STANDARD_MEALS:
                if text in meal.lower() and meal not in matches:
                    matches.append(meal)

            if matches:
                for match in matches[:5]:
                    self.suggestions_listbox.insert(tk.END, match)
                self.suggestions_frame.pack()
            else:
                self.suggestions_frame.pack_forget()
        else:
            self.suggestions_frame.pack_forget()

    def on_suggestion_select(self, event):
        if self.suggestions_listbox.curselection():
            selected = self.suggestions_listbox.get(self.suggestions_listbox.curselection())
            self.meal_name.delete(0, tk.END)
            self.meal_name.insert(0, selected)
            self.suggestions_frame.pack_forget()

    def add_meal(self):
        if not self.user:
            return
        name = self.meal_name.get().strip()
        try:
            cal = int(self.meal_cal.get().strip())
        except:
            messagebox.showerror("❌ Ошибка", "Введите корректное число калорий")
            return
        if not name:
            messagebox.showerror("❌ Ошибка", "Введите название блюда")
            return

        today = datetime.date.today().isoformat()
        found = False
        for entry in self.user.history:
            if entry['date'] == today:
                entry['meals'].append({'name': name, 'calories': cal})
                found = True
                break
        if not found:
            self.user.history.append({'date': today, 'meals': [{'name': name, 'calories': cal}]})

        if name not in self.meal_history:
            self.meal_history.append(name)

        save_users()
        self.meal_name.delete(0, tk.END)
        self.meal_cal.delete(0, tk.END)
        self.suggestions_frame.pack_forget()
        self.update_display()


class CheckinFrame(tk.Frame):
    def __init__(self, parent, main_frame):
        super().__init__(parent)
        self.main_frame = main_frame
        self.user = None
        self.create_widgets()

    def create_widgets(self):
        self.info_label = tk.Label(self, text="", font=("Arial", 12))
        self.info_label.pack(pady=10)

        # Форма опроса
        form_frame = tk.LabelFrame(self, text="📋 Ежедневный опрос", padx=10, pady=10)
        form_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(form_frame, text="😰 Уровень стресса (1-10):").pack(anchor="w")
        self.stress = tk.Scale(form_frame, from_=1, to=10, orient="horizontal", length=300)
        self.stress.set(5)
        self.stress.pack()

        tk.Label(form_frame, text="😊 Удовлетворённость днём (1-10):").pack(anchor="w", pady=(10, 0))
        self.satisfaction = tk.Scale(form_frame, from_=1, to=10, orient="horizontal", length=300)
        self.satisfaction.set(5)
        self.satisfaction.pack()

        self.checkin_btn = tk.Button(form_frame, text="✅ Пройти опрос", command=self.check_in,
                                     bg="#007bff", fg="white", width=20)
        self.checkin_btn.pack(pady=10)

        # Календарь с историей
        cal_frame = tk.LabelFrame(self, text="📅 Календарь опросов", padx=10, pady=10)
        cal_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Навигация по месяцам
        nav_frame = tk.Frame(cal_frame)
        nav_frame.pack()

        self.prev_month_btn = tk.Button(nav_frame, text="◀", command=self.prev_month)
        self.prev_month_btn.pack(side="left", padx=5)

        self.month_label = tk.Label(nav_frame, text="", font=("Arial", 12, "bold"))
        self.month_label.pack(side="left", padx=20)

        self.next_month_btn = tk.Button(nav_frame, text="▶", command=self.next_month)
        self.next_month_btn.pack(side="left", padx=5)

        # Сетка календаря
        self.calendar_frame = tk.Frame(cal_frame)
        self.calendar_frame.pack(pady=10)

        # Дни недели
        days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for i, day in enumerate(days):
            tk.Label(self.calendar_frame, text=day, font=("Arial", 10, "bold"),
                     width=6, relief="ridge").grid(row=0, column=i, padx=1, pady=1)

        # Ячейки календаря
        self.calendar_cells = []
        for row in range(1, 7):
            row_cells = []
            for col in range(7):
                cell = tk.Label(self.calendar_frame, text="", width=6, height=2,
                                relief="sunken", bg="white", font=("Arial", 9))
                cell.grid(row=row, column=col, padx=1, pady=1)
                row_cells.append(cell)
            self.calendar_cells.append(row_cells)

        self.current_year = datetime.date.today().year
        self.current_month = datetime.date.today().month
        self.update_calendar()

    def update_for_user(self, user):
        self.user = user
        self.update_display()
        self.update_calendar()

    def update_display(self):
        if not self.user:
            return
        today = datetime.date.today().isoformat()
        already = any(ch['date'] == today for ch in self.user.checkins)

        if already:
            self.info_label.config(text="✅ Вы уже прошли опрос сегодня", fg="green")
            self.stress.config(state="disabled")
            self.satisfaction.config(state="disabled")
            self.checkin_btn.config(state="disabled")
        else:
            self.info_label.config(text="📋 Пожалуйста, оцените ваше состояние за сегодня", fg="black")
            self.stress.config(state="normal")
            self.satisfaction.config(state="normal")
            self.checkin_btn.config(state="normal")

    def update_calendar(self):
        if not self.user:
            return

        self.month_label.config(text=f"{calendar.month_name[self.current_month]} {self.current_year}")

        # Очистка ячеек
        for row in self.calendar_cells:
            for cell in row:
                cell.config(text="", bg="white")

        # Получение календаря
        cal = calendar.monthcalendar(self.current_year, self.current_month)

        # Создание словаря checkins по датам
        checkin_dict = {}
        for ch in self.user.checkins:
            try:
                date = datetime.datetime.strptime(ch['date'], "%Y-%m-%d").date()
                if date.month == self.current_month and date.year == self.current_year:
                    checkin_dict[date.day] = ch
            except:
                pass

        # Заполнение ячеек
        for week_idx, week in enumerate(cal):
            if week_idx >= len(self.calendar_cells):
                break
            for day_idx, day in enumerate(week):
                if day == 0:
                    continue
                if day_idx >= len(self.calendar_cells[week_idx]):
                    break

                cell = self.calendar_cells[week_idx][day_idx]
                cell.config(text=str(day))

                if day in checkin_dict:
                    ch = checkin_dict[day]
                    stress = ch.get('stress', 5)
                    satisfaction = ch.get('satisfaction', 5)

                    # Цветовая кодировка
                    if stress <= 3 and satisfaction >= 7:
                        cell.config(bg="#d4edda")  # Зелёный - отлично
                    elif stress <= 5 and satisfaction >= 5:
                        cell.config(bg="#fff3cd")  # Жёлтый - нормально
                    else:
                        cell.config(bg="#f8d7da")  # Красный - стресс

                    # Тултип с информацией
                    tooltip = f"Стресс: {stress}/10\nУдовл.: {satisfaction}/10"
                    cell.bind("<Enter>", lambda e, t=tooltip: self.show_tooltip(e, t))
                    cell.bind("<Leave>", self.hide_tooltip)

        self.tooltip = None

    def show_tooltip(self, event, text):
        if self.tooltip:
            self.tooltip.destroy()
        x = event.x_root + 10
        y = event.y_root + 10
        self.tooltip = tk.Toplevel(self)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tooltip, text=text, background="#333",
                         foreground="white", relief="solid", borderwidth=1,
                         padx=5, pady=3)
        label.pack()

    def hide_tooltip(self, event):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

    def prev_month(self):
        self.current_month -= 1
        if self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        self.update_calendar()

    def next_month(self):
        self.current_month += 1
        if self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        self.update_calendar()

    def check_in(self):
        if not self.user:
            return
        today = datetime.date.today().isoformat()
        if any(ch['date'] == today for ch in self.user.checkins):
            messagebox.showinfo("ℹ️ Инфо", "Сегодня вы уже прошли опрос.")
            return

        stress = self.stress.get()
        satisfaction = self.satisfaction.get()
        self.user.checkins.append({'date': today, 'stress': stress, 'satisfaction': satisfaction})
        update_streak(self.user)
        save_users()
        messagebox.showinfo("✅ Спасибо", "Ваши ответы сохранены!")
        self.update_display()
        self.update_calendar()

        if hasattr(self.main_frame, 'streak_frame'):
            self.main_frame.streak_frame.update_display()


class StreakFrame(tk.Frame):
    def __init__(self, parent, main_frame):
        super().__init__(parent)
        self.main_frame = main_frame
        self.user = None
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="🔥 Ваша серия дней", font=("Arial", 16, "bold")).pack(pady=20)

        self.streak_label = tk.Label(self, text="", font=("Arial", 48, "bold"), fg="#ff6b35")
        self.streak_label.pack()

        tk.Label(self, text="дней подряд", font=("Arial", 14)).pack()

        self.fire_label = tk.Label(self, text="🔥", font=("Arial", 60))
        self.fire_label.pack(pady=10)

        self.motivation_label = tk.Label(self, text="", font=("Arial", 12), fg="gray")
        self.motivation_label.pack(pady=10)

    def update_for_user(self, user):
        self.user = user
        self.update_display()

    def update_display(self):
        if self.user:
            streak = self.user.streak
            self.streak_label.config(text=str(streak))

            if streak == 0:
                msg = "Начните сегодня! 💪"
            elif streak < 7:
                msg = "Отличное начало! Продолжайте! 🌟"
            elif streak < 30:
                msg = "Вы формируете привычку! 🔥"
            else:
                msg = "Вы настоящий чемпион! 🏆"
            self.motivation_label.config(text=msg)


class ShareFrame(tk.Frame):
    def __init__(self, parent, main_frame):
        super().__init__(parent)
        self.main_frame = main_frame
        self.user = None
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="📤 Поделитесь своими успехами!",
                 font=("Arial", 16, "bold")).pack(pady=20)

        self.preview_box = scrolledtext.ScrolledText(self, height=5, width=50)
        self.preview_box.pack(pady=15)

        self.share_btn = tk.Button(self, text="📱 Поделиться", command=self.share,
                                   bg="#6f42c1", fg="white", width=20)
        self.share_btn.pack(pady=10)

        tk.Label(self, text="Доступные платформы:", fg="gray").pack(pady=10)
        platforms_frame = tk.Frame(self)
        platforms_frame.pack()
        for platform in ["📘 Facebook", "📸 Instagram", "🐦 Twitter", "💬 Telegram"]:
            tk.Label(platforms_frame, text=platform, padx=10).pack(side="left")

    def update_for_user(self, user):
        self.user = user
        if user:
            message = f"Я уже {user.streak} дней держу диету💪 #ЗОЖ #WeightLossHelper"
            self.preview_box.delete("1.0", tk.END)
            self.preview_box.insert("1.0", message)

    def share(self):
        if self.user:
            message = f"Я уже {self.user.streak} дней держу диету💪 #ЗОЖ"
            messagebox.showinfo("📱 Поделиться",
                                f"Пост готов к публикации:\n\n{message}\n\n(Скопируйте и разместите в соцсетях)")


class QuizFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.quizzes = load_quizzes()
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="🧠 Тесты о здоровом питании",
                 font=("Arial", 16, "bold")).pack(pady=15)

        self.question_label = tk.Label(self, text="", font=("Arial", 12), wraplength=500)
        self.question_label.pack(pady=20)

        self.options_frame = tk.Frame(self)
        self.options_frame.pack()

        self.options_var = tk.IntVar(value=-1)

        self.next_btn = tk.Button(self, text="➡️ Следующий вопрос",
                                  command=self.next_question, bg="#6f42c1", fg="white")
        self.next_btn.pack(pady=20)

        self.score_label = tk.Label(self, text="", font=("Arial", 12, "bold"))
        self.score_label.pack(pady=10)

        self.current_q = 0
        self.score = 0
        self.show_question()

    def show_question(self):
        if self.current_q < len(self.quizzes):
            q = self.quizzes[self.current_q]
            self.question_label.config(text=f"Вопрос {self.current_q + 1}: {q['question']}")

            for widget in self.options_frame.winfo_children():
                widget.destroy()
            self.options_var.set(-1)

            for idx, opt in enumerate(q['options']):
                tk.Radiobutton(self.options_frame, text=opt, variable=self.options_var,
                               value=idx, anchor="w", width=50).pack(pady=3)
        else:
            self.question_label.config(text="🎉 Тест завершён!")
            for widget in self.options_frame.winfo_children():
                widget.destroy()
            self.next_btn.config(state="disabled")
            percentage = (self.score / len(self.quizzes)) * 100
            self.score_label.config(text=f"Ваш результат: {self.score} из {len(self.quizzes)} ({percentage:.0f}%)")

    def next_question(self):
        if self.current_q >= len(self.quizzes):
            return
        selected = self.options_var.get()
        if selected == -1:
            messagebox.showwarning("⚠️ Внимание", "Выберите вариант ответа")
            return
        if selected == self.quizzes[self.current_q]['correct']:
            self.score += 1
        self.current_q += 1
        self.show_question()


class DietFrame(tk.Frame):
    def __init__(self, parent, main_frame):
        super().__init__(parent)
        self.main_frame = main_frame
        self.user = None
        self.create_widgets()

    def create_widgets(self):
        self.label = tk.Label(self, text="", font=("Arial", 14, "bold"))
        self.label.pack(pady=15)

        self.diet_list = scrolledtext.ScrolledText(self, height=10, width=60)
        self.diet_list.pack(pady=10, fill="both", expand=True)

        tips_frame = tk.LabelFrame(self, text="💡 Советы по питанию", padx=10, pady=10)
        tips_frame.pack(fill="x", padx=20, pady=10)

        tips = [
            "🥤 Пейте больше воды в течение дня",
            "🍎 Ешьте больше овощей и фруктов",
            "⏰ Старайтесь есть в одно и то же время",
            "😴 Получайте достаточно сна (7-8 часов)"
        ]

        for tip in tips:
            tk.Label(tips_frame, text=tip, anchor="w").pack(pady=2, fill="x")

    def update_for_user(self, user):
        self.user = user
        if user:
            diet_names = {
                'low_cal': '🥗 Низкокалорийная',
                'gluten_free': '🌾 Безглютеновая',
                'vegetarian': '🥬 Вегетарианская',
                'religious': '🙏 Религиозная'
            }
            self.label.config(text=f"Примеры рационов: {diet_names.get(user.diet_type, user.diet_type)}")

            plans = load_diet_plans()
            items = plans.get(user.diet_type, plans['low_cal'])
            self.diet_list.delete("1.0", tk.END)

            for i, item in enumerate(items, 1):
                self.diet_list.insert("1.0", f"• {item}\n")
        else:
            self.diet_list.delete("1.0", tk.END)


class NewsFrame(tk.Frame):
    def __init__(self, parent, main_frame):
        super().__init__(parent)
        self.main_frame = main_frame
        self.user = None
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="📰 Новостная лента", font=("Arial", 16, "bold")).pack(pady=10)

        self.news_list = scrolledtext.ScrolledText(self, height=12, width=70)
        self.news_list.pack(pady=10, fill="both", expand=True)

        pub_frame = tk.LabelFrame(self, text="✍️ Опубликовать свой пост", padx=10, pady=10)
        pub_frame.pack(fill="x", padx=20, pady=10)

        self.post_entry = tk.Text(pub_frame, height=4, width=60)
        self.post_entry.pack(pady=5)

        tk.Button(pub_frame, text="📤 Опубликовать", command=self.add_post,
                  bg="#28a745", fg="white", width=20).pack(pady=5)

        if not news_posts:
            default_posts = [
                {'author': 'Администрация',
                 'content': 'Добро пожаловать в WeightLoss Helper! Здесь вы найдёте поддержку и мотивацию.',
                 'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")},
                {'author': 'Эксперт',
                 'content': 'Совет дня: Начинайте день со стакана тёплой воды с лимоном!',
                 'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
            ]
            news_posts.extend(default_posts)
            save_news()

    def update_for_user(self, user):
        self.user = user
        self.refresh_news()

    def refresh_news(self):
        global news_posts
        self.news_list.delete("1.0", tk.END)
        for post in reversed(news_posts[-15:]):
            self.news_list.insert("1.0",
                                  f"📅 {post['date']}\n👤 {post['author']}\n\n{post['content']}\n\n{'─' * 50}\n")

    def add_post(self):
        if not self.user:
            messagebox.showerror("❌ Ошибка", "Необходимо войти")
            return
        content = self.post_entry.get("1.0", tk.END).strip()
        if not content:
            messagebox.showerror("❌ Ошибка", "Введите текст поста")
            return

        post = {
            'author': self.user.username,
            'content': content,
            'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        news_posts.append(post)
        save_news()
        self.post_entry.delete("1.0", tk.END)
        self.refresh_news()
        messagebox.showinfo("✅ Успех", "Пост добавлен в ленту!")


class SettingsFrame(tk.Frame):
    def __init__(self, parent, main_frame):
        super().__init__(parent)
        self.main_frame = main_frame
        self.user = None
        self.diet_buttons = {}
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="⚙️ Настройки профиля", font=("Arial", 16, "bold")).pack(pady=15)

        # Текущие настройки
        current_frame = tk.LabelFrame(self, text="📊 Текущие настройки", padx=10, pady=10)
        current_frame.pack(fill="x", padx=20, pady=10)

        self.current_cal_label = tk.Label(current_frame, text="", font=("Arial", 11))
        self.current_cal_label.pack(anchor="w", pady=5)

        self.current_diet_label = tk.Label(current_frame, text="", font=("Arial", 11))
        self.current_diet_label.pack(anchor="w", pady=5)

        # Изменение настроек
        edit_frame = tk.LabelFrame(self, text="✏️ Изменить настройки", padx=10, pady=10)
        edit_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(edit_frame, text="Новая норма калорий:").pack(anchor="w")
        self.new_cal_entry = tk.Entry(edit_frame, width=40)
        self.new_cal_entry.pack(pady=5)

        tk.Label(edit_frame, text="Новый тип диеты:").pack(anchor="w", pady=(10, 0))
        self.new_diet_var = tk.StringVar(value="low_cal")
        diet_frame = tk.Frame(edit_frame)
        diet_frame.pack(pady=5)

        self.new_diet_buttons = {}

        def on_new_diet_select():
            for btn in self.new_diet_buttons.values():
                btn.config(bg="SystemButtonFace")
            selected = self.new_diet_var.get()
            if selected in self.new_diet_buttons:
                self.new_diet_buttons[selected].config(bg="#d4edda")

        diets = [
            ("🥗 Низкокалорийная", "low_cal"),
            ("🌾 Безглютеновая", "gluten_free"),
            ("🥬 Вегетарианская", "vegetarian"),
            ("🙏 Религиозная", "religious")
        ]

        for text, value in diets:
            btn = tk.Radiobutton(diet_frame, text=text, variable=self.new_diet_var,
                                 value=value, command=on_new_diet_select,
                                 indicatoron=False, width=18, anchor="w",
                                 relief="raised", bd=2)
            btn.pack(side="left", padx=5, pady=5)
            self.new_diet_buttons[value] = btn

        on_new_diet_select()

        tk.Button(edit_frame, text="💾 Сохранить изменения", command=self.save_settings,
                  bg="#28a745", fg="white", width=20).pack(pady=15)

        self.status_label = tk.Label(self, text="", font=("Arial", 10))
        self.status_label.pack(pady=5)

        # Статистика
        stats_frame = tk.LabelFrame(self, text="📈 Ваша статистика", padx=10, pady=10)
        stats_frame.pack(fill="x", padx=20, pady=10)

        self.stats_label = tk.Label(stats_frame, text="", font=("Arial", 10), justify="left")
        self.stats_label.pack(anchor="w")

    def update_for_user(self, user):
        self.user = user
        if user:
            diet_names = {
                'low_cal': '🥗 Низкокалорийная',
                'gluten_free': '🌾 Безглютеновая',
                'vegetarian': '🥬 Вегетарианская',
                'religious': '🙏 Религиозная'
            }
            self.current_cal_label.config(text=f"🔥 Калории: {user.calorie_limit} ккал/день")
            self.current_diet_label.config(text=f"🍽️ Диета: {diet_names.get(user.diet_type, user.diet_type)}")
            self.new_cal_entry.delete(0, tk.END)
            self.new_cal_entry.insert(0, str(user.calorie_limit))
            self.new_diet_var.set(user.diet_type)
            on_new_diet_select()
            self.status_label.config(text="")

            # Статистика
            total_days = len(user.checkins)
            avg_stress = sum(ch.get('stress', 5) for ch in user.checkins) / max(total_days, 1)
            avg_satisfaction = sum(ch.get('satisfaction', 5) for ch in user.checkins) / max(total_days, 1)

            stats_text = (
                f"📅 Всего опросов пройдено: {total_days}\n"
                f"😰 Средний стресс: {avg_stress:.1f}/10\n"
                f"😊 Средняя удовлетворённость: {avg_satisfaction:.1f}/10\n"
                f"🔥 Текущая серия: {user.streak} дней"
            )
            self.stats_label.config(text=stats_text)

    def save_settings(self):
        if not self.user:
            return
        try:
            new_cal = int(self.new_cal_entry.get().strip())
            if new_cal < 500 or new_cal > 5000:
                raise ValueError()
        except:
            messagebox.showerror("❌ Ошибка", "Введите корректное число калорий (500-5000)")
            return

        self.user.calorie_limit = new_cal
        self.user.diet_type = self.new_diet_var.get()
        save_users()

        self.status_label.config(text="✅ Настройки сохранены!", fg="green")
        self.main_frame.update_for_user(self.user)

        if hasattr(self.main_frame, 'calorie_frame'):
            self.main_frame.calorie_frame.update_display()


if __name__ == "__main__":
    app = App()
    app.mainloop()