from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import random
import os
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

app.config['SECRET_KEY'] = 'agrigo-secret-key-change-in-production'

# ✅ Configure Upload Folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ==========================
# 🔐 Flask-Login Setup
# ==========================
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'error'

# In-memory user store (replace with a database later)
users = {}


class User(UserMixin):
    def __init__(self, email):
        self.id = email
        data = users.get(email, {})
        self.first_name = data.get('first_name', '')
        self.last_name  = data.get('last_name', '')


@login_manager.user_loader
def load_user(email):
    if email in users:
        return User(email)
    return None


# ==========================
# 🔐 Sign Up
# ==========================
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name  = request.form.get('last_name',  '').strip()
        email      = request.form.get('email',      '').strip().lower()
        password   = request.form.get('password',   '')
        confirm    = request.form.get('confirm_password', '')
        terms      = request.form.get('terms')

        if not all([first_name, last_name, email, password, confirm]):
            flash('All fields are required.', 'error')
            return render_template('signup.html')

        if email in users:
            flash('An account with that email already exists.', 'error')
            return render_template('signup.html')

        if len(password) < 8:
            flash('Password must be at least 8 characters.', 'error')
            return render_template('signup.html')

        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html')

        if not terms:
            flash('You must accept the Terms of Service.', 'error')
            return render_template('signup.html')

        users[email] = {
            'first_name':    first_name,
            'last_name':     last_name,
            'password_hash': generate_password_hash(password),
        }

        user = User(email)
        login_user(user)
        flash(f'Welcome, {first_name}! Your account has been created.', 'success')
        return redirect(url_for('index'))

    return render_template('signup.html')


# ==========================
# 🔐 Login
# ==========================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user_data = users.get(email)

        if not user_data or not check_password_hash(user_data['password_hash'], password):
            flash('Invalid email or password.', 'error')
            return render_template('login.html')

        user = User(email)
        login_user(user)
        flash(f'Welcome back, {user.first_name}!', 'success')
        next_page = request.args.get('next')
        return redirect(next_page or url_for('index'))

    return render_template('login.html')


# ==========================
# 🔐 Logout
# ==========================
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been signed out.', 'success')
    return redirect(url_for('login'))


# ==========================
# 🏠 Home Page
# ==========================
@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    return render_template('index.html')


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
    else:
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
    else:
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
    else:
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
def send_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ==========================
# 🚀 Run App
# ==========================
if __name__ == '__main__':
    app.run(debug=True)