# ============================================================
# 🔐 AUTH — paste this into app.py
# Install deps first:  pip install flask-login werkzeug
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import (
    LoginManager, UserMixin,
    login_user, logout_user, login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash

# ------------------------------------
# Minimal in-memory user store
# Replace with SQLAlchemy / MongoDB etc.
# ------------------------------------
users = {}   # { email: { 'first_name', 'last_name', 'password_hash' } }

# ------------------------------------
# Flask-Login setup  (add ONCE to app)
# ------------------------------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'           # redirect here if @login_required fails
login_manager.login_message_category = 'error'


class User(UserMixin):
    """Thin wrapper so Flask-Login is happy."""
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

        # ── Validation ──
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

        # ── Create user ──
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

        # Redirect to page the user was trying to access (if any)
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
# 🔒 Protect existing routes
# Add @login_required decorator to any route you want to guard.
# Example:
#
# @app.route('/crop-recommendation', ...)
# @login_required          ← add this line
# def crop_recommendation():
#     ...
# ==========================
