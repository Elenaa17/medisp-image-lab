# Day 7 — Rebuild Async Training and Add Live Progress

## Workshop goal

Starting from the Day 6 application, rebuild the queue and worker, restore the asynchronous training API, then add WebSocket progress updates. The current checkpoint intentionally has no Redis, Celery, Channels, training API, or polling. The training models, migrations, scikit-learn pipeline, metrics, and storage-backed `.joblib` helper are already present. The training button stays disabled until the classroom reaches the client step.

Work through the steps in order. Each Codex prompt is deliberately small: run it for that step only, inspect the diff, execute the listed commands, and verify the result before moving on.

For Redis broker and result-backend concepts, see the [Celery documentation on backends and brokers](https://docs.celeryq.dev/en/main/getting-started/backends-and-brokers/index.html).

## 1. Add Redis to Docker Compose

Redis will hold task messages for the worker. It does not execute training.

**Codex prompt**

> Add a Redis 7 service with a health check and persistent data volume to `docker-compose.yml`. Do not add a Celery worker or change Django yet.

**Commands**

```bash
docker compose config
docker compose up -d redis
docker compose exec redis redis-cli ping
```

**Expected result:** Compose accepts the file and Redis returns `PONG`.

**Verify:** Run `docker compose ps redis` and confirm the service is healthy.

## 2. Integrate Celery with Django

The Django project needs a Celery application that reads settings and discovers tasks.

**Codex prompt**

> Add Celery configuration to Django: create the Celery app, load Django settings with the `CELERY_` namespace, enable task autodiscovery, and expose the app from the project package. Add only the Celery dependency and broker settings; do not add a worker service or training task.

**Commands**

```bash
cd backend
python -m pip install -r requirements.txt
python manage.py check
cd ..
```

**Expected result:** Django starts without import errors and Celery is configured to use the Compose Redis URL.

**Verify:** Inspect the Celery app's broker URL from Django's environment/configuration and confirm it targets `redis:6379` in Compose.

## 3. Add a Celery worker service

The worker is a separate process that receives queued messages and runs Python tasks.

**Codex prompt**

> Add a single-concurrency Celery worker service to Docker Compose using the backend image and source volume. Make it wait for Redis health. Add a tiny `ml.celery_health_check` task so we can test the worker before training.

**Commands**

```bash
docker compose config
docker compose up --build -d
docker compose logs --tail=50 worker
docker compose exec worker celery -A medisp_image_lab inspect ping
```

**Expected result:** The worker reaches its ready state and `inspect ping` reports `pong`.

**Verify:** Run the health-check task from `backend` with `python manage.py shell` and confirm its result is `celery worker ready`.

## 4. Restore the asynchronous training task and API

The API will create a `TrainingJob`, enqueue its ID, and return without waiting for fitting. The worker will call the existing pipeline and persistence helper.

**Codex prompt**

> Restore the authenticated, owner-scoped training-job POST/list/detail/download API and a Celery task that runs `fit_random_forest`, persists the result with `persist_training_result`, and records failures safely. Return HTTP 202 after enqueueing. Do not add frontend polling or WebSockets yet; preserve the existing models and migrations.

**Commands**

```bash
docker compose exec backend python manage.py check
docker compose exec backend python manage.py test ml.test_training_pipeline ml.test_model_persistence
```

**Expected result:** The endpoint accepts a valid owned dataset and returns a `PENDING` job promptly; a worker later completes it or records a failure.

**Verify:** Submit a request with an authenticated token, then inspect the job in SQLite or call its detail endpoint. Confirm that completed jobs have metrics and a `.joblib` model record.

## 5. Verify training status through REST

Before adding live updates, confirm the normal API can report the job lifecycle.

**Codex prompt**

> Add focused API tests for authenticated job creation, owner scoping, detail status, and model download. Keep status in SQLite and do not add polling code to React.

**Commands**

```bash
docker compose exec backend python manage.py test ml.test_training_api
curl -H "Authorization: Token $TOKEN" http://localhost:8000/api/ml/training-jobs/
```

**Expected result:** The API returns only the signed-in user's jobs, with `PENDING`, `RUNNING`, `COMPLETED`, or `FAILED` status as applicable.

**Verify:** Start one job and refresh its detail URL until it reaches a terminal state. Confirm metrics/model metadata appear only after successful training.

## 6. Add Django Channels and ASGI

Channels will let Django accept WebSocket connections in addition to HTTP requests.

**Codex prompt**

> Install and configure Django Channels, add a Channels ASGI application that routes HTTP through Django and reserves a WebSocket router, and update the backend command to serve the ASGI app. Do not create a consumer or Redis channel layer yet.

**Commands**

```bash
docker compose build backend
docker compose up -d backend
docker compose logs --tail=40 backend
docker compose exec backend python manage.py check
docker compose exec backend python -c "from django.conf import settings; from medisp_image_lab.asgi import application; print(settings.ASGI_APPLICATION); print(type(application).__name__, sorted(application.application_mapping))"
```

**Expected result:** The backend starts under ASGI and existing HTTP/API routes continue to work.

**Verify:** Open the app and exercise login and dataset import, then confirm ordinary HTTP requests still succeed.

## 7. Add a WebSocket consumer and routing

The consumer will authenticate a connection and subscribe it to one training job's event group.

**Codex prompt**

> Add a Channels WebSocket consumer and URL routing for a training job progress stream. Authenticate the user and allow subscription only when the job belongs to one of their datasets. Add a focused connection/authorization test; do not configure Redis channel layers yet.

**Commands**

```bash
docker compose exec backend python manage.py test ml.test_training_websocket
docker compose logs --tail=40 backend
```

**Expected result:** An authorized client can connect to its job stream; anonymous and cross-owner connections are rejected.

**Verify:** Use the project's WebSocket test client or a browser console connection and check the accept/reject behavior for owned and unowned job IDs.

## 8. Configure the Redis channel layer

The channel layer distributes events between the worker and the ASGI server processes.

**Codex prompt**

> Configure Channels to use `channels_redis` with the existing Redis service and add the dependency. Keep the Celery broker and Channels layer on separate Redis logical databases or clearly documented prefixes. Add a channel-layer connectivity test.
> Add a minimal React WebSocket connection indicator to the ML page. Let the user enter a training-job ID, connect to that job's stream with the existing DRF token, and show a green light only after the authenticated socket opens. Show a clear disconnected or rejected state when it closes; keep this as a connection demo without progress rendering, training controls, or polling.

**Commands**

```bash
docker compose up --build -d backend redis frontend
docker compose exec backend python manage.py test ml.test_channel_layer ml.test_training_websocket
docker compose exec frontend npm test -- --watchAll=false --runTestsByPath src/TrainingPanel.test.js
docker compose ps redis backend frontend
```

**Expected result:** Django, Redis, and the frontend start, the channel-layer test can send and receive a test event, and the UI indicator turns green for an owned job's authenticated WebSocket connection.

**Verify:** Confirm the Channels layer points to the Redis hostname inside Compose, the connectivity test passes, and the browser Network panel shows a successful WebSocket upgrade (`101`) for an owned job. Try an unowned job and confirm the socket is rejected and the indicator does not turn green.

## 9. Emit Celery training progress events

The task will publish lifecycle and progress events while retaining SQLite as the authoritative job record.

**Codex prompt**

> Update the training task to send job-group events for queued, running, progress, completed, and failed states through the configured Channels layer. Keep persisted TrainingJob state and metrics authoritative, and do not change the scikit-learn evaluation semantics.

**Commands**

```bash
docker compose up -d celery-worker
docker compose exec backend python manage.py test ml.test_training_pipeline ml.test_model_persistence ml.test_training_websocket
docker compose logs --tail=80 celery-worker
```

**Expected result:** A running job publishes ordered status/progress events and finishes with a terminal event; failures are visible without exposing stack traces to clients.

**Verify:** Connect a test WebSocket, start a training job, and confirm the event stream reaches the same terminal status stored in SQLite.

## 10. Add the React WebSocket client and live progress display

Replace REST polling with a job-scoped WebSocket connection. Keep a REST refresh path for reconnects and final authoritative results.

**Codex prompt**

> Enable the training controls and restore the training UI. After the API returns a job ID, connect to its authenticated WebSocket stream and render status and progress events live. Remove interval polling; refresh the job once after reconnect and on terminal events. Preserve the existing metrics and `.joblib` download display.
> Reuse the WebSocket connection indicator from Step 8 and expand it into the full job progress display.

**Commands**

```bash
cd frontend
npm test -- --watchAll=false
npm run build
cd ..
docker compose up --build
```

**Expected result:** Starting training returns promptly, the page shows live progress without periodic REST polling, and completed metrics/model download remain available.

**Verify:** Import the sample classification CSV, start training, watch progress update in the browser, and download the resulting `.joblib` file.
