# HOW TO: Create Your First Django Project
**Reading time: 2–3 minutes**

### What is Django?

Django is a Python web framework used to build web applications quickly and securely.

It provides built-in functionality for URLs, database management, authentication, an administration panel and much more.

Let's create your first Django project!

### 1. Create and activate your virtual environment

Navigate to your project folder:

```bash
mkdir my-project
cd my-project
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 2. Install Django

With your virtual environment activated, install Django:

```bash
pip install django
```

Check the installation:

```bash
django-admin --version
```

### 3. Create your Django project

Run:

```bash
django-admin startproject backend .
```

This creates your Django project in the current folder.

Your structure should look something like this:

```text
my-project/
│
├── .venv/
├── backend/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── manage.py
└──
```

**What are these files?**

- `manage.py`: Command-line utility for managing your project.
- `settings.py`: Project configuration.
- `urls.py`: Defines your application URLs.
- `asgi.py` / `wsgi.py`: Entry points for deployment servers.

### 4. Run your first Django server

Start the development server:

```bash
python manage.py runserver
```

Open your browser and visit:

http://127.0.0.1:8000/

You should see the Django welcome page!

To stop the server, press `CTRL + C` in your terminal.

### 5. Create your first Django application

A Django project can contain multiple applications, each responsible for a specific functionality.

Create your first app:

```bash
python manage.py startapp core
```

This creates a `core` folder containing files such as:

- `views.py`: Handles application logic.
- `models.py`: Defines database models.
- `admin.py`: Configures the admin interface.
- `apps.py`: Application configuration.

Add your application to `INSTALLED_APPS` in `backend/settings.py`:

```python
INSTALLED_APPS = [
    ...
    'core',
]
```

### 6. Prepare your database

Django uses migrations to manage database changes.

Run:

```bash
python manage.py migrate
```

This creates the default database tables.

### 7. Create an administrator

Create a superuser to access Django's administration panel:

```bash
python manage.py createsuperuser
```

Follow the instructions to set your username, email and password.

Start the server again and visit:

http://127.0.0.1:8000/admin/

Log in with your superuser credentials.

---

### Remember: Your Essential Django Commands

| Command | What it does |
|---|---|
| `pip install django` | Installs Django |
| `django-admin startproject` | Creates a project |
| `python manage.py runserver` | Starts the development server |
| `python manage.py startapp` | Creates an application |
| `python manage.py migrate` | Applies database migrations |
| `python manage.py createsuperuser` | Creates an administrator |

### The Golden Rule

**Create Environment → Install Django → Create Project → Create App → Migrate → Run.**

That's it! You now have a working Django project with its own Python environment, database and administration panel.