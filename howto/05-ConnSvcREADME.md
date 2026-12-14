## 1. Install Django REST Framework

Activate your Python virtual environment and run:

```bash
pip install djangorestframework
```

Add it to `backend/settings.py`:

```python
INSTALLED_APPS = [
    ...
    'rest_framework',
    'core',
]
```

## 2. Create your first Django API endpoint

Open `core/views.py` and add:

```python
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def hello(request):
    return Response({
        'message': 'Hello from Django!'
    })
```

Now open `backend/urls.py`:

```python
from django.contrib import admin
from django.urls import path
from core.views import hello

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/hello/', hello),
]
```

Your API endpoint is now available at:

`http://localhost:8000/api/hello/`

You can test it directly in your browser.

Expected response:

```json
{
    "message": "Hello from Django!"
}
```

## 3. Configure React to communicate with Django

We will use Vite's proxy feature to forward API requests to Django.

Open `frontend/vite.config.js` and configure:

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
```

**What does this do?**

Whenever React requests an address starting with `/api`, Vite forwards that request to Django on port 8000.

This also avoids CORS issues during local development.

## 4. Make a request from React

Open `frontend/src/App.jsx` and replace its contents with:

```jsx
import { useEffect, useState } from 'react'

function App() {
  const [message, setMessage] = useState('Loading...')

  useEffect(() => {
    fetch('/api/hello/')
      .then(response => {
        if (!response.ok) {
          throw new Error('API request failed')
        }
        return response.json()
      })
      .then(data => setMessage(data.message))
      .catch(error => setMessage(error.message))
  }, [])

  return (
    <div>
      <h1>React + Django</h1>
      <p>{message}</p>
    </div>
  )
}

export default App
```

React now calls Django and displays the response.

## 5. Run both applications

You need two terminal windows.

**Terminal 1 – Django backend**

From your main project directory, with your virtual environment activated:

```bash
python manage.py runserver 8000
```

**Terminal 2 – React frontend**

Navigate to the frontend folder:

```bash
cd frontend
npm run dev
```

Open your browser:

`http://localhost:3000`

You should see:

**React + Django**

Hello from Django!

Congratulations! Your React frontend is now communicating with your Django backend.

---

## 6. Understand the communication flow

**The connection works like this:**

**React sends a request to /api/hello/.**

**Vite forwards the request to Django on port 8000.**

**Django processes the request and returns JSON.**

**React receives the JSON and updates the page.**

Here is what happens behind the scenes:

```text
       BROWSER
          |
          |
    React Frontend
  localhost:3000
          |
          | GET /api/hello/
          |
      Vite Proxy
          |
          | Forward request
          |
    Django Backend
  localhost:8000
          |
          |
      API Response
       JSON Data
          |
          |
     React receives
       the data
          |
          |
    Updates the UI
```

### Remember: Important concepts

| Component | Responsibility |
|---|---|
| React | User interface |
| Vite | Frontend development server and proxy |
| Django | Backend logic |
| Django REST Framework | Creates REST APIs |
| JSON | Data exchanged between frontend and backend |

### The Golden Rule

**React requests → Vite forwards → Django processes → JSON response → React updates.**

You now have the foundation of a full-stack application!

**Next recommended HOW TO:** Implement Django authentication and connect React login and registration forms to the Django backend.
