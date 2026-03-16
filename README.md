# 🛍️ Lorena Store

A Django-based eCommerce web application built as part of the HyperionDev Software Engineering Bootcamp (Task 19).

Lorena Store allows **Merchants** to manage their stores and products, and **Buyers** to browse products, add them to a cart, place orders, and leave reviews.

---

## Features

- Role-based authentication (Buyer / Merchant / Admin)
- Merchant store and product management (full CRUD)
- Session-based shopping cart with quantity selection
- Checkout with email invoice
- Verified and unverified product reviews
- Password reset via email with expiring token
- MySQL database backend

---

## Requirements

- Python 3.12+
- **Django 6.0.3** (latest version as of March 3, 2026 — verified on [PyPI](https://pypi.org/project/Django/))
- MySQL Server
- A Gmail account with an App Password (for email features)

> This project was built and tested with Django 6.0.3. The version was confirmed using:
> ```bash
> python -m django --version  # returns 6.0.3
> python manage.py migrate    # no errors
> python manage.py runserver  # runs successfully on http://127.0.0.1:8000/
> ```

> All dependencies and their exact versions are listed in [`requirements.txt`](./requirements.txt).
> Install them with `pip install -r requirements.txt`.

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/lorendra06/LorenaStore.git
cd LorenaStore
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Mac / Linux
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up the `.env` file

Copy the example file and fill in your own values:

```bash
# Mac / Linux
cp .env.example .env

# Windows Command Prompt
copy .env.example .env
```

Then open `.env` and update each value:

```env
SECRET_KEY=your-secret-key-here

DB_NAME=lorena_store
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306

EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-gmail-app-password
```

> **Note:** For `EMAIL_HOST_PASSWORD` use a Gmail App Password, not your regular Gmail password.
> You can generate one at: Google Account → Security → 2-Step Verification → App Passwords.

### 5. Create the MySQL database

Log into MySQL and run:

```sql
CREATE DATABASE lorena_store CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'your_mysql_username'@'localhost' IDENTIFIED BY 'your_mysql_password';
GRANT ALL PRIVILEGES ON lorena_store.* TO 'your_mysql_username'@'localhost';
FLUSH PRIVILEGES;
```

### 6. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create a superuser (optional)

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

The app will be available at: **http://127.0.0.1:8000/**

---

## User Roles

| Role | Access |
|------|--------|
| **Buyer** | Browse products, cart, checkout, orders, reviews |
| **Merchant** | Create and manage stores and products |
| **Admin** | Full access via `/admin/` |

---

## Project Structure

```
LorenaStore/
├── cookie_app/
│   ├── templates/        # HTML templates
│   ├── models.py         # Database models
│   ├── views.py          # Application logic
│   ├── urls.py           # URL routes
│   ├── forms.py          # Django forms
│   └── context_processors.py
├── lorena_store/
│   ├── settings.py       # Project settings
│   └── urls.py           # Main URL config
├── Planning/             # Project planning documents
├── .env                  # Secret credentials (never commit)
├── .env.example          # Template for .env
├── requirements.txt      # Python dependencies
└── manage.py
```

---

## ⚠️ Important

- Never commit your `.env` file — it is listed in `.gitignore`
- Always use `.env.example` as the template when setting up the project on a new machine
