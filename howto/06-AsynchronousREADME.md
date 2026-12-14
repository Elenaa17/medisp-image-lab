# HOW TO: Set Up Asynchronous Tasks with Celery and Redis

**Goal:** Configure Celery and Redis in Django to run background tasks asynchronously.

## 1. Understand how it works

- **Django:** Sends a task request.
- **Redis:** Temporarily stores the task in a queue.
- **Celery:** Picks up the task and executes it in the background.

The workflow looks like this:

```text
React Frontend
      |
      v
Django Backend
      |
      v
   Celery
      |
      v
    Redis
      |
      v
Celery Worker
      |
      v
Background Task
```

For example, when a user registers, Django can immediately respond while Celery sends a welcome email in the background.

## 2. Install Celery and Redis

Activate your Python virtual environment and install the required packages:

```bash
pip install celery redis
```

Update your dependencies:

```bash
pip freeze > requirements.txt
```

## 3. Start Redis

The easiest way to run Redis locally is with Docker.

```bash
docker run -d \
  --name redis \
  -p 6379:6379 \
  redis:7-alpine
```

Check that Redis is running:

```bash
docker ps
```

Redis should now be available at:

`redis://localhost:6379/0`

If you don't use Docker, you can install and run Redis using a supported Redis distribution for your operating system.

## 4. Configure Celery in Django

Inside your `backend/` folder, create a file called `celery.py`.

**backend/celery.py**

```python
import os

from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

app = Celery('backend')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()
```

This configures Celery to use your Django settings and automatically discover tasks inside installed Django apps.

## 5. Connect Celery to Django

Open `backend/__init__.py` and add:

```python
from .celery import app as celery_app

__all__ = ('celery_app',)
```

Now open `backend/settings.py` and add these settings:

```python
CELERY_BROKER_URL = 'redis://localhost:6379/0'

CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'

CELERY_ACCEPT_CONTENT = ['json']

CELERY_TASK_SERIALIZER = 'json'

CELERY_RESULT_SERIALIZER = 'json'
```

Celery will use Redis to receive tasks and store their results.

## 6. Create your first asynchronous task

Inside your Django app, create a file called `tasks.py`.

**core/tasks.py**

```python
import time

from celery import shared_task


@shared_task
def send_welcome_email(email):
    print(f'Sending welcome email to {email}')

    # Simulate a time-consuming task
    time.sleep(5)

    print('Email sent successfully!')

    return 'Email sent'
```

The `@shared_task` decorator tells Celery that this function can run as a background task.

## 7. Trigger the task from Django

Open `core/views.py` and add:

```python
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .tasks import send_welcome_email


@api_view(['POST'])
def trigger_email(request):
    email = request.data.get('email')

    if not email:
        return Response({'error': 'Email is required'}, status=400)

    task = send_welcome_email.delay(email)

    return Response({
        'message': 'Email task started!',
        'task_id': task.id,
    })
```

Add the endpoint to `backend/urls.py`:

```python
from django.contrib import admin
from django.urls import path

from core.views import trigger_email

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/send-email/', trigger_email),
]
```

The important part is:

```python
send_welcome_email.delay(email)
```

`.delay()` sends the task to Celery instead of executing it directly. Django can return a response while the worker processes the task.

## 8. Start everything

You now need three running processes, each in a separate terminal.

**Terminal 1 — Redis**

If Redis is running in Docker, you don't need to start it again. Otherwise, start your Redis server.

**Terminal 2 — Django**

From your project root:

```bash
python manage.py runserver 8000
```

**Terminal 3 — Celery Worker**

From your project root, with your virtual environment activated:

```bash
celery -A backend worker -l info --pool=solo
```

The `--pool=solo` option is useful for local development on Windows. On Linux and macOS, you can generally use Celery's default worker pool instead.

## 9. Test your asynchronous task

Send a POST request to:

`http://localhost:8000/api/send-email/`

With this JSON body:

```json
{
    "email": "test@example.com"
}
```

You should immediately receive a response similar to:

```json
{
    "message": "Email task started!",
    "task_id": "some-task-id"
}
```

Check the Celery terminal. You should see the task being executed.

The five-second delay happens in the background, not while Django waits to return its response.

## 10. Project Folder Structure

Your project should now look like this:

```text
my-project/
│
├── .venv/
│
├── backend/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── core/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tasks.py
│   ├── tests.py
│   └── views.py
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
├── manage.py
└── requirements.txt
```

## Bonus: Gather System Information Asynchronously

Let's create another example that demonstrates a complete background-task workflow.

We'll create an endpoint:

`POST /api/system-info/`

It will start a Celery task that gathers extended information about the Django server. When the task finishes, the user can retrieve the results through another endpoint.

### A. Install psutil

We'll use `psutil` to collect system information.

```bash
pip install psutil
pip freeze > requirements.txt
```

### B. Create the system information task

Open `core/tasks.py` and add:

```python
import os
import platform
import sys
import time

import psutil

from celery import shared_task


@shared_task
def gather_system_info():

    # Simulate a time-consuming operation
    time.sleep(3)

    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(os.path.abspath(os.sep))

    return {
        'hostname': platform.node(),
        'operating_system': platform.system(),
        'os_version': platform.version(),
        'architecture': platform.machine(),
        'python_version': sys.version,
        'cpu_count': psutil.cpu_count(),
        'cpu_usage_percent': psutil.cpu_percent(interval=1),
        'memory': {
            'total_gb': round(memory.total / (1024 ** 3), 2),
            'available_gb': round(memory.available / (1024 ** 3), 2),
            'usage_percent': memory.percent,
        },
        'disk': {
            'total_gb': round(disk.total / (1024 ** 3), 2),
            'free_gb': round(disk.free / (1024 ** 3), 2),
            'usage_percent': disk.percent,
        },
    }
```

The task gathers:

- Hostname and operating system.
- OS version and architecture.
- Python version.
- Number of CPUs and CPU usage.
- Total and available RAM.
- Disk capacity and available space.

The result is a Python dictionary that Celery can serialize as JSON.

### C. Create the API endpoints

Open `core/views.py` and add:

```python
from celery.result import AsyncResult

from rest_framework.decorators import api_view
from rest_framework.response import Response

from .tasks import gather_system_info


@api_view(['POST'])
def system_info(request):

    # Start the background task
    task = gather_system_info.delay()

    return Response({
        'message': 'System information gathering started!',
        'task_id': task.id,
        'status_url': f'/api/system-info/{task.id}/',
    })


@api_view(['GET'])
def system_info_result(request, task_id):

    # Retrieve the task state and result
    task = AsyncResult(task_id)

    if task.state in ['PENDING', 'STARTED', 'RETRY']:
        return Response({
            'status': task.state,
            'message': 'System information is being gathered...',
        })

    if task.state == 'SUCCESS':
        return Response({
            'status': 'SUCCESS',
            'system_info': task.result,
        })

    if task.state == 'FAILURE':
        return Response({
            'status': 'FAILURE',
            'message': 'System information gathering failed.',
        }, status=500)

    return Response({
        'status': task.state,
    })
```

### D. Register the endpoints

Open `backend/urls.py`:

```python
from django.contrib import admin
from django.urls import path

from core.views import (
    trigger_email,
    system_info,
    system_info_result,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/send-email/', trigger_email),

    path('api/system-info/', system_info),
    path('api/system-info/<str:task_id>/', system_info_result),
]
```

### E. Test the complete workflow

**1. Start the task**

Send a POST request:

`http://localhost:8000/api/system-info/`

You immediately receive:

```json
{
    "message": "System information gathering started!",
    "task_id": "abc123",
    "status_url": "/api/system-info/abc123/"
}
```

**2. Check the task status**

Send a GET request using the returned task ID:

`http://localhost:8000/api/system-info/abc123/`

While the task is running:

```json
{
    "status": "STARTED",
    "message": "System information is being gathered..."
}
```

**3. Retrieve the results**

Once the task finishes, send the same GET request again:

```json
{
    "status": "SUCCESS",
    "system_info": {
        "hostname": "my-server",
        "operating_system": "Linux",
        "os_version": "Example OS version",
        "architecture": "x86_64",
        "python_version": "3.x",
        "cpu_count": 8,
        "cpu_usage_percent": 12.5,
        "memory": {
            "total_gb": 16.0,
            "available_gb": 8.5,
            "usage_percent": 46.8
        },
        "disk": {
            "total_gb": 250.0,
            "free_gb": 120.0,
            "usage_percent": 52.0
        }
    }
}
```

The values above are illustrative. Your actual results will depend on the machine running Django.

**How does it work?**

1. React or another client sends a POST request.
2. Django creates a Celery task and returns its ID.
3. Celery gathers the system information in the background.
4. Celery stores the result in Redis.
5. The client periodically checks the result endpoint.
6. When the task succeeds, Django returns the collected information.

**Important:** This example is for learning. In a real application, protect these endpoints with authentication and authorization. System information can reveal details about your infrastructure. Also, use task IDs associated with the requesting user rather than allowing unrestricted access to arbitrary task results.

## Golden Rule

**Never run long-running tasks directly inside a Django request.** Send them to Celery using `.delay()` or `.apply_async()` and let a worker process them in the background.

Examples of tasks you can handle with Celery:

- Sending emails.
- Processing uploaded files.
- Generating PDF reports.
- Fetching data from external APIs.
- Running scheduled background jobs.
- Gathering system information.

**Note:** This is a local development setup. For production, use environment variables for Redis configuration, secure your Redis connection, and run Celery workers as managed services.