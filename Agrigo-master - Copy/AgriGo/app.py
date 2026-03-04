from flask import Flask, render_template, request, send_from_directory, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
import random
import os
import json
from werkzeug.utils import secure_filename
from functions import (
    img_predict,
    get_diseases_classes,
    get_crop_recommendation,
    get_fertilizer_recommendation,
    soil_types,
    Crop_types,
    crop_list
)

app = Flask(__name__)
random.seed(0)

app.config['SECRET_KEY'] = os.urandom(24)

# ✅ Configure Upload Folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ✅ Simple file-based user store (replace with a real DB in production)
USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'users.json')

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f)

# ✅ Flask-Login & Bcrypt setup
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'

class User(UserMixin):
    def __init__(self, id, username, email):
        self.id = id
        self.username = username
        self.email = email

@login_manager.user_loader
def load_user(user_id):
    users = load_users()
    if user_id in users:
        u = users[user_id]
        return User(id=user_id, username=u['username'], email=u['email'])
    return None


# ==========================
# 🏠 Home Page
# ==========================
@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')


# ==========================
# 🔐 Signup
# ==========================
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        # Basic validation
        if not username or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('signup.html')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('signup.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('signup.html')

        users = load_users()

        # Check for duplicate email
        for u in users.values():
            if u['email'] == email:
                flash('Email already registered.', 'danger')
                return render_template('signup.html')

        # Create new user
        user_id = str(len(users) + 1)
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        users[user_id] = {
            'username': username,
            'email': email,
            'password': hashed_pw
        }
        save_users(users)

        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')


# ==========================
# 🔑 Login
# ==========================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = True if request.form.get('remember') else False

        users = load_users()

        # Find user by email
        matched_id = None
        matched_user = None
        for uid, u in users.items():
            if u['email'] == email:
                matched_id = uid
                matched_user = u
                break

        if matched_user and bcrypt.check_password_hash(matched_user['password'], password):
            user_obj = User(id=matched_id, username=matched_user['username'], email=email)
            login_user(user_obj, remember=remember)
            next_page = request.args.get('next')
            flash(f'Welcome back, {matched_user["username"]}!', 'success')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')


# ==========================
# 🚪 Logout
# ==========================
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# ==========================
# 🌱 Crop Recommendation
# ==========================
@app.route('/crop-recommendation', methods=['GET', 'POST'])
@login_required
def crop_recommendation():
    if request.method == "POST":
        to_predict_list = request.form.to_dict()
        to_predict_list = list(to_predict_list.values())
        to_predict_list = list(map(float, to_predict_list))
        result = get_crop_recommendation(to_predict_list)
        return render_template("recommend_result.html", result=result)
    return render_template('crop-recommend.html')


# ==========================
# 🌾 Fertilizer Recommendation
# ==========================
@app.route('/fertilizer-recommendation', methods=['GET', 'POST'])
@login_required
def fertilizer_recommendation():
    if request.method == "POST":
        to_predict_list = request.form.to_dict()
        to_predict_list = list(to_predict_list.values())
        to_predict_list = list(map(float, to_predict_list))
        result = get_fertilizer_recommendation(
            num_features=to_predict_list[:-2],
            cat_features=to_predict_list[-2:]
        )
        return render_template("recommend_result.html", result=result)
    return render_template(
        'fertilizer-recommend.html',
        soil_types=enumerate(soil_types),
        crop_types=enumerate(Crop_types)
    )


# ==========================
# 🍅 Crop Disease Detection
# ==========================
@app.route('/crop-disease', methods=['POST', 'GET'])
@login_required
def find_crop_disease():
    if request.method == "GET":
        return render_template('crop-disease.html', crops=crop_list)

    if "file" not in request.files:
        return "No file uploaded"

    file = request.files["file"]
    if file.filename == "":
        return "No selected file"

    crop = request.form["crop"]
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)

    prediction = img_predict(file_path, crop)
    result = get_diseases_classes(crop, prediction)

    return render_template(
        'disease-prediction-result.html',
        image_file_name=filename,
        result=result
    )


# ==========================
# 📂 Serve Uploaded Images
# ==========================
@app.route('/uploads/<filename>')
@login_required
def send_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ==========================
# 🚀 Run App
# ==========================
if __name__ == '__main__':
    app.run(debug=True)