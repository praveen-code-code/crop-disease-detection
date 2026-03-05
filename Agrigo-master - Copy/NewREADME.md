# 🌱 AgrIGo
**AI-Powered Smart Farming Web Application**

---

## 📋 Table of Contents
1. [Project Overview](#1-project-overview)
2. [System Requirements](#2-system-requirements)
3. [Project Structure](#3-project-structure)
4. [How to Install](#4-how-to-install)
5. [How to Run](#5-how-to-run)
6. [User Authentication](#6-user-authentication)
7. [Application Routes](#7-application-routes)
8. [Common Errors & Fixes](#8-common-errors--fixes)
9. [requirements.txt Contents](#9-requirementstxt-contents)

---

## 1. Project Overview

AgrIGo is a Flask-based web application that uses machine learning to help farmers make data-driven decisions. It provides three core AI-powered services:

- 🌾 **Crop Recommendation** — analyzes soil and weather data to suggest the best crop
- 💊 **Fertilizer Recommendation** — analyzes soil and crop type to suggest the best fertilizer
- 🍅 **Crop Disease Detection** — detects diseases from uploaded crop leaf images

Only registered and logged-in users can access the farming tools.

---

## 2. System Requirements

**Software**
- Python 3.12 or higher
- pip (Python package manager)
- A modern web browser (Chrome, Firefox, Edge)

**Hardware**
- Minimum 4 GB RAM (8 GB recommended for TensorFlow)
- 500 MB free disk space

---

## 3. Project Structure

```
AgriGo/
  app.py                  ← Main Flask application
  functions.py            ← ML model helper functions
  requirements.txt        ← Python dependencies
  models/                 ← Saved ML models
  static/                 ← CSS, JS, images
  templates/
    index.html            ← Home page
    login.html            ← Login page
    signup.html           ← Sign up page
    crop-recommend.html
    fertilizer-recommend.html
    crop-disease.html
    recommend_result.html
    disease-prediction-result.html
  uploads/                ← Uploaded images (auto-created)
```

---

## 4. How to Install

Follow every step in order. Do not skip any step.

### Step 1 — Install Python 3.12

Download from: https://www.python.org/downloads/

> ⚠️ **IMPORTANT:** During installation, check **"Add Python to PATH"** before clicking Install Now.

Verify the installation:
```bash
python --version
# Expected: Python 3.12.x
```

---

### Step 2 — Open Terminal in the Project Folder

```bash
cd "C:\Users\YourName\Desktop\Agrigo-master - Copy\AgriGo"
```

Confirm you are in the right folder:
```bash
dir
# You should see: app.py, functions.py, requirements.txt
```

---

### Step 3 — Create a Virtual Environment

```bash
python -m venv venv
```

> This creates a `venv/` folder inside your project. Only do this once.

---

### Step 4 — Activate the Virtual Environment

**Windows (Command Prompt):**
```bash
venv\Scripts\activate
```

**Windows (PowerShell):**
```bash
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

> ✅ You should see `(venv)` at the start of your terminal prompt.

---

### Step 5 — Upgrade pip and setuptools

```bash
python -m pip install --upgrade pip setuptools
```

---

### Step 6 — Install All Dependencies

```bash
pip install -r requirements.txt
```

> ⏳ This may take 5–15 minutes. TensorFlow alone is ~300 MB.  
> When done you will see: `Successfully installed ...`

---

### ✅ Installation Checklist

```
[ ]  Python 3.12 installed and "Add Python to PATH" was checked
[ ]  Terminal is open inside the AgriGo folder
[ ]  Virtual environment created  (venv/ folder exists)
[ ]  Virtual environment activated  ((venv) shown in terminal)
[ ]  pip and setuptools upgraded
[ ]  pip install -r requirements.txt completed with no errors
```

---

## 5. How to Run

> Complete all installation steps first. Then follow these steps **every time** you want to start AgrIGo.

### Step 1 — Open Terminal in the Project Folder

```bash
cd "C:\Users\YourName\Desktop\Agrigo-master - Copy\AgriGo"
```

---

### Step 2 — Activate the Virtual Environment

```bash
venv\Scripts\activate
```

> ⚠️ You must do this every time. Without it, Flask will not be found.

---

### Step 3 — Start the Flask Server

```bash
python app.py
```

You will see:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

> 🚫 Do NOT close this terminal window while using the app.

---

### Step 4 — Open in Browser

```
http://127.0.0.1:5000
```

You will be redirected to the **Login page** automatically. Click **Sign Up** if this is your first time.

---

### Step 5 — Use the Application

| Feature | How to Access |
|---|---|
| Sign Up | Click "Sign Up" on the login page |
| Login | Enter email and password |
| Crop Recommendation | Services → Crop Recommendation |
| Fertilizer Recommendation | Services → Fertilizer Recommendation |
| Crop Disease Detection | Services → Crop Diseases → upload image |
| Logout | Click your name in the top-right navbar |

---

### Step 6 — Stop the Server

```bash
Ctrl + C
```

---

### ⚡ Quick Start (copy & paste every time)

```bash
cd "C:\Users\YourName\Desktop\Agrigo-master - Copy\AgriGo"
venv\Scripts\activate
python app.py
```

Then open: **http://127.0.0.1:5000**

---

## 6. User Authentication

AgrIGo requires login to access all features.

- **Sign Up** at `/signup` — enter name, email, password (min. 8 characters)
- **Login** at `/login` — enter email and password
- **Logout** — click Logout in the navbar

> **Note:** Accounts are stored in memory and reset when the server restarts. To persist accounts, integrate SQLite or PostgreSQL.

---

## 7. Application Routes

| Method | URL | Access | Description |
|---|---|---|---|
| GET | `/login` | Public | Login page |
| POST | `/login` | Public | Process login |
| GET | `/signup` | Public | Sign up page |
| POST | `/signup` | Public | Process sign up |
| GET | `/logout` | 🔒 Login Required | Log out user |
| GET | `/` | 🔒 Login Required | Home page |
| GET/POST | `/crop-recommendation` | 🔒 Login Required | Crop recommendation |
| GET/POST | `/fertilizer-recommendation` | 🔒 Login Required | Fertilizer recommendation |
| GET/POST | `/crop-disease` | 🔒 Login Required | Disease detection |
| GET | `/uploads/<filename>` | 🔒 Login Required | Serve uploaded images |

---

## 8. Common Errors & Fixes

**`ModuleNotFoundError: No module named 'flask_login'`**
```bash
pip install Flask-Login
```

**`ModuleNotFoundError: No module named 'pkg_resources'`**
```bash
python -m pip install --upgrade pip setuptools
```

**`Address already in use` (Port 5000 busy)**
```bash
set FLASK_RUN_PORT=5001 && python app.py
# Then visit http://127.0.0.1:5001
```

**TensorFlow import error on Python 3.12**
```bash
pip install tensorflow-cpu>=2.16.0
```

**`TemplateNotFound: login.html`**  
Make sure `login.html` and `signup.html` are inside the `templates/` folder, not the root.

**`(venv)` not appearing in PowerShell**
```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then run activate again
```

---

## 9. requirements.txt Contents

```
Flask==2.0.3
Flask-Login==0.6.3
Werkzeug==2.0.3
Jinja2==3.1.0
MarkupSafe==2.1.1
itsdangerous==2.1.1
click==8.0.4
numpy>=1.26.0
Pillow>=10.0.0
scikit-learn>=1.3.0
scipy>=1.11.0
joblib>=1.3.0
threadpoolctl>=3.2.0
requests>=2.28.0
tensorflow-cpu>=2.16.0
keras>=3.0.0
```

---

*AgrIGo — Grow Smarter with AI 🌾*