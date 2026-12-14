# HOW TO: Dockerize Django, React, Redis and Celery

**Goal:** Run the entire full-stack application using Docker and Docker Compose instead of installing and starting every service manually.

## 1. Understand the basic concepts

Before writing configuration files, let's understand what Docker does.

### What is Docker?

Docker allows you to package an application and its dependencies into an isolated environment called a **container**.

A container includes everything the application needs to run, making it easier to run consistently across different machines.

### Important Docker concepts

| Concept | Meaning |
|---|---|
| Image | A blueprint used to create containers. |
| Container | A running instance of an image. |
| Dockerfile | Instructions for building an image. |
| Volume | A way to share or persist files outside a container. |
| Network | Allows containers to communicate. |
| Docker Compose | A tool for managing multiple containers together. |

### How will our project work?

We'll have four main services:

```text
             Docker Compose
                   |
       +-----------+-----------+
       |           |           |
    Frontend    Backend      Redis
     React      Django         |
       |           |           |
       |           +-------- Celery
       |                       |
       +-----------------------+
```

- **Frontend:** React application served by Vite.
- **Backend:** Django REST API.
- **Redis:** Message broker and Celery result backend.
- **Celery:** Background task worker.

All services will run in separate containers but communicate through a shared Docker network.

## 2. Install Docker

Download and install Docker Desktop:

[Docker Desktop](https://www.docker.com/products/docker-desktop/?utm_source=chatgpt.com)

Docker Desktop includes Docker Engine, Docker CLI and Docker Compose.

Verify your installation:

```bash
docker --version
docker compose version
```

Both commands should return version information.

## 3. Create the backend Dockerfile

In the project root's `backend/` directory, create a file named `Dockerfile`.

**backend/Dockerfile**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

What happens here?

1. Start with a Python image.
2. Set `/app` as the working directory.
3. Install Python dependencies.
4. Copy the project files.
5. Expose port `8000`.
6. Start the Django development server.

**Important:** We use `0.0.0.0` instead of `localhost` so Django accepts connections from outside its container.

## 4. Create the frontend Dockerfile

Inside the `frontend/` directory, create another file named `Dockerfile`.

**frontend/Dockerfile**

```dockerfile
FROM node:22-alpine

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

This Dockerfile:

1. Starts with a Node.js image.
2. Sets `/app` as the working directory.
3. Installs npm dependencies.
4. Copies the React application.
5. Exposes port `3000`.
6. Starts the Vite development server.

## 5. Update the Vite configuration

Previously, our Vite proxy forwarded API requests to:

`http://localhost:8000`

Inside Docker, `localhost` refers to the current container, not the Django container.

Docker Compose provides service-name DNS, so we can communicate with Django using its service name: `backend`.

Update `frontend/vite.config.js`:

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://backend:8000',
        changeOrigin: true,
      },
    },
  },
})
```

Now React can send API requests through the Docker network to Django.

## 6. Configure Django for Docker

Open `backend/settings.py`.

Make sure you import `os`:

```python
import os
```

Configure allowed hosts:

```python
ALLOWED_HOSTS = os.getenv(
    'DJANGO_ALLOWED_HOSTS',
    'localhost,127.0.0.1,backend'
).split(',')
```

Configure Celery to use the Redis container:

```python
CELERY_BROKER_URL = os.getenv(
    'CELERY_BROKER_URL',
    'redis://localhost:6379/0'
)

CELERY_RESULT_BACKEND = os.getenv(
    'CELERY_RESULT_BACKEND',
    'redis://localhost:6379/0'
)
```

We use environment variables because the Redis address will be different depending on whether Django runs locally or inside Docker.

## 7. Create Docker Compose

This is the most important file.

In your project root, create:

**compose.yml**

```yaml
services:

  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile

    container_name: django_backend

    command: python manage.py runserver 0.0.0.0:8000

    volumes:
      - .:/app

    ports:
      - "8000:8000"

    environment:
      DJANGO_ALLOWED_HOSTS: localhost,127.0.0.1,backend
      CELERY_BROKER_URL: redis://redis:6379/0
      CELERY_RESULT_BACKEND: redis://redis:6379/0

    depends_on:
      redis:
        condition: service_healthy


  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile

    container_name: react_frontend

    command: npm run dev -- --host 0.0.0.0

    volumes:
      - ./frontend:/app
      - /app/node_modules

    ports:
      - "3000:3000"

    depends_on:
      - backend


  redis:
    image: redis:7-alpine

    container_name: redis_server

    ports:
      - "6379:6379"

    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5


  celery:
    build:
      context: .
      dockerfile: backend/Dockerfile

    container_name: celery_worker

    command: celery -A backend worker -l info

    volumes:
      - .:/app

    environment:
      DJANGO_ALLOWED_HOSTS: localhost,127.0.0.1,backend
      CELERY_BROKER_URL: redis://redis:6379/0
      CELERY_RESULT_BACKEND: redis://redis:6379/0

    depends_on:
      redis:
        condition: service_healthy
```

Let's understand a few important things:

- `build`: Tells Docker how to build the service image.
- `ports`: Maps a container port to your computer.
- `volumes`: Shares project files with the container.
- `environment`: Defines environment variables.
- `depends_on`: Defines startup dependencies.
- `container_name`: Gives the container a recognizable name.

Notice that both Django and Celery use:

`redis://redis:6379/0`

The hostname `redis` is the Compose service name. Docker resolves it automatically.

## 8. Add a Docker .dockerignore file

Create a `.dockerignore` file in the project root:

```text
.venv/
__pycache__/
*.pyc
.git/
.env
node_modules/
dist/
*.sqlite3
```

Also create `frontend/.dockerignore`:

```text
node_modules/
dist/
.git/
.env
```

These files prevent unnecessary files from being copied into Docker build contexts.

**Note:** If you use SQLite for development, don't exclude its database from runtime volumes. The `.dockerignore` rule only affects the build context.

## 9. Start the entire application

Open a terminal in your project root.

Build the images and start all services:

```bash
docker compose up --build
```

Docker will:

1. Build the Django image.
2. Build the React image.
3. Start Redis.
4. Start Django.
5. Start the Celery worker.
6. Start React.

You can now access:

| Service | Address |
|---|---|
| React | http://localhost:3000 |
| Django API | http://localhost:8000 |
| Django Admin | http://localhost:8000/admin |
| Redis | localhost:6379 |

All four services are running inside containers!

## 10. Useful Docker commands

These are the commands you'll use most frequently.

**Start everything in the background:**

```bash
docker compose up -d
```

**Rebuild images and start services:**

```bash
docker compose up --build
```

**Stop all services:**

```bash
docker compose down
```

**See running containers:**

```bash
docker compose ps
```

**See application logs:**

```bash
docker compose logs -f
```

**See logs for Django only:**

```bash
docker compose logs -f backend
```

**See Celery logs:**

```bash
docker compose logs -f celery
```

**Open a terminal inside Django:**

```bash
docker compose exec backend bash
```

**Run Django migrations:**

```bash
docker compose exec backend python manage.py migrate
```

**Create a Django superuser:**

```bash
docker compose exec backend python manage.py createsuperuser
```

**Restart a specific service:**

```bash
docker compose restart backend
```

## 11. Project Folder Structure

Your project should now look like this:

```text
my-project/
│
├── .venv/
│
├── backend/
│   ├── __init__.py
│   ├── celery.py
│   ├── Dockerfile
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
│   └── views.py
│
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── package.json
│   └── vite.config.js
│
├── .dockerignore
├── .gitignore
├── compose.yml
├── manage.py
└── requirements.txt
```

## Golden Rule

**One service, one container.**

Keep Django, React, Redis and Celery separate. Docker Compose connects them and manages their lifecycle.

Remember:

- Dockerfile defines how to build an image.
- Image is the blueprint.
- Container is the running application.
- Docker Compose manages all your containers together.

**Production note:** This guide uses development servers, source-code bind mounts and an exposed Redis port to make local development easy. Before production, use a production-ready Django server, build and serve React's static assets, secure Redis, configure persistent storage where needed, and manage secrets through environment variables or a secrets manager.