from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# ==================== Настройки ====================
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


# ==================== Модели ====================
class User(UserMixin):
    def __init__(self, id, username, email, password_hash, calorie_limit, diet_type):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.calorie_limit = calorie_limit
        self.diet_type = diet_type
        self.history = []
        self.streak = 0
        self.checkins = []
        self.news_posts = []

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# ==================== Глобальные переменные ====================
users_db = {}
news_posts = []
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


# ==================== Загрузка/сохранение ====================
def load_users():
    global users_db
    data = load_json(USERS_FILE, {})
    users_db = {}

    for username, info in data.items():
        # 🔧 Обратная совместимость со старой версией
        password_hash = info.get('password_hash')
        if not password_hash and 'password' in info:
            password_hash = generate_password_hash(info['password'])
            info['password_hash'] = password_hash
            del info['password']
            save_json(USERS_FILE, data)

        user = User(username, username, info['email'], password_hash,
                    info['calorie_limit'], info['diet_type'])
        user.history = info.get('history', [])
        user.streak = info.get('streak', 0)
        user.checkins = info.get('checkins', [])
        user.news_posts = info.get('news_posts', [])
        users_db[username] = user


def save_users():
    data = {}
    for username, user in users_db.items():
        data[username] = {
            'email': user.email,
            'password_hash': user.password_hash,
            'calorie_limit': user.calorie_limit,
            'diet_type': user.diet_type,
            'history': user.history,
            'streak': user.streak,
            'checkins': user.checkins,
            'news_posts': user.news_posts
        }
    save_json(USERS_FILE, data)


def load_news():
    global news_posts
    news_posts = load_json(NEWS_FILE, [])
    if not news_posts:
        news_posts.extend([
            {'author': 'Администрация', 'content': 'Добро пожаловать! Начните свой путь к здоровому образу жизни! 🍏',
             'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")},
            {'author': 'Нутрициолог',
             'content': 'Совет дня: Пейте стакан воды за 30 минут до еды для улучшения пищеварения 💧',
             'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
        ])
        save_json(NEWS_FILE, news_posts)


def save_news():
    save_json(NEWS_FILE, news_posts)


def load_quizzes():
    return load_json(QUIZZES_FILE, [
        {"question": "Какой продукт является источником полезных жиров?",
         "options": ["Сливочное масло", "Авокадо", "Белый хлеб", "Сахар"], "correct": 1},
        {"question": "Сколько воды рекомендуется выпивать в день?",
         "options": ["1 литр", "2 литра", "5 литров", "0.5 литра"], "correct": 1},
        {"question": "Какой продукт богат белком?",
         "options": ["Куриная грудка", "Картофель", "Яблоко", "Рис"], "correct": 0}
    ])


def load_diet_plans():
    return load_json(DIET_PLANS_FILE, {
        'low_cal': ["Овсянка с ягодами (300 ккал)", "Куриная грудка с овощами (400 ккал)",
                    "Рыба на пару с рисом (450 ккал)"],
        'gluten_free': ["Безглютеновые хлебцы с авокадо (250 ккал)", "Курица с киноа (400 ккал)",
                        "Овощное рагу (300 ккал)"],
        'vegetarian': ["Тофу с овощами (350 ккал)", "Чечевичный суп (280 ккал)", "Гречка с грибами (320 ккал)"],
        'religious': ["Постный борщ (200 ккал)", "Рыба запечённая (350 ккал)", "Овощное рагу (300 ккал)"]
    })


# ==================== Вспомогательные функции ====================
@login_manager.user_loader
def load_user(username):
    return users_db.get(username)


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


# ==================== Роуты ====================
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'login':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '').strip()
            user = users_db.get(username)

            if user and user.check_password(password):
                login_user(user)
                return redirect(url_for('dashboard'))
            else:
                flash('❌ Неверный логин или пароль', 'error')

        elif action == 'register':
            username = request.form.get('reg_username', '').strip()
            email = request.form.get('reg_email', '').strip()
            password = request.form.get('reg_password', '').strip()

            try:
                calorie_limit = int(request.form.get('reg_calorie_limit', '').strip())
            except:
                flash('❌ Введите корректное число калорий', 'error')
                return render_template('login.html')

            if username in users_db:
                flash('❌ Пользователь уже существует', 'error')
                return render_template('login.html')

            diet_type = request.form.get('diet_type', 'low_cal')
            password_hash = generate_password_hash(password)

            user = User(username, username, email, password_hash, calorie_limit, diet_type)
            users_db[username] = user
            save_users()

            flash('✅ Регистрация успешна! Теперь войдите.', 'success')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    today_calories = get_today_calories(current_user)
    progress_percent = min((today_calories / current_user.calorie_limit) * 100,
                           100) if current_user.calorie_limit > 0 else 0

    today_meals = []
    today = datetime.date.today().isoformat()
    for entry in current_user.history:
        if entry['date'] == today:
            today_meals = entry['meals']
            break

    already_checked_in = any(ch['date'] == today for ch in current_user.checkins)

    diet_names = {
        'low_cal': '🥗 Низкокалорийная',
        'gluten_free': '🌾 Безглютеновая',
        'vegetarian': '🥬 Вегетарианская',
        'religious': '🙏 Религиозная'
    }

    return render_template('dashboard.html',
                           user=current_user,
                           today_calories=today_calories,
                           progress_percent=progress_percent,
                           today_meals=today_meals,
                           already_checked_in=already_checked_in,
                           diet_name=diet_names.get(current_user.diet_type, current_user.diet_type),
                           news_posts=news_posts[-10:],
                           quizzes=load_quizzes(),
                           diet_plans=load_diet_plans())


# ==================== API Эндпоинты ====================
@app.route('/api/add_meal', methods=['POST'])
@login_required
def add_meal():
    data = request.json
    name = data.get('name', '').strip()
    try:
        calories = int(data.get('calories', 0))
    except:
        return jsonify({'success': False, 'message': 'Некорректное число калорий'}), 400

    if not name:
        return jsonify({'success': False, 'message': 'Введите название блюда'}), 400

    today = datetime.date.today().isoformat()
    found = False

    for entry in current_user.history:
        if entry['date'] == today:
            entry['meals'].append({'name': name, 'calories': calories})
            found = True
            break

    if not found:
        current_user.history.append({'date': today, 'meals': [{'name': name, 'calories': calories}]})

    save_users()
    return jsonify({'success': True, 'total': get_today_calories(current_user)})


@app.route('/api/checkin', methods=['POST'])
@login_required
def checkin():
    data = request.json
    today = datetime.date.today().isoformat()

    if any(ch['date'] == today for ch in current_user.checkins):
        return jsonify({'success': False, 'message': 'Уже пройдено сегодня'}), 400

    stress = int(data.get('stress', 5))
    satisfaction = int(data.get('satisfaction', 5))

    current_user.checkins.append({'date': today, 'stress': stress, 'satisfaction': satisfaction})
    update_streak(current_user)
    save_users()

    return jsonify({'success': True, 'streak': current_user.streak})


@app.route('/api/add_news', methods=['POST'])
@login_required
def add_news():
    data = request.json
    content = data.get('content', '').strip()

    if not content:
        return jsonify({'success': False, 'message': 'Введите текст'}), 400

    post = {
        'author': current_user.username,
        'content': content,
        'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    news_posts.append(post)
    save_news()

    return jsonify({'success': True})


@app.route('/api/share', methods=['GET'])
@login_required
def share():
    message = f"Я уже {current_user.streak} дней держу диету 💪 #ЗОЖ #WeightLossHelper"
    return jsonify({'success': True, 'message': message})


if __name__ == '__main__':
    load_users()
    load_news()
    app.run(debug=True, host='0.0.0.0', port=5000)