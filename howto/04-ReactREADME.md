# HOW TO: Set Up React as Your Frontend
**Reading time: 2–3 minutes**

### What is React?

React is a JavaScript library used to build interactive user interfaces.

We will use **React + Vite** to create our frontend and Django to handle the backend, business logic and database.

### 1. Install Node.js

React requires Node.js and npm (Node Package Manager).

Download the LTS version from:

https://nodejs.org/

Verify the installation:

```bash
node --version
npm --version
```

Vite requires Node.js 20.19+ or 22.12+.

### 2. Navigate to your project folder

Open a new terminal at your main project directory (the same level as `backend` and `manage.py`).

Create the React frontend using Vite:

```bash
npm create vite@latest frontend -- --template react
```

This creates a new folder called `frontend` with a basic React application.

### 3. Install dependencies

Navigate into the frontend folder:

```bash
cd frontend
npm install
```

This installs the packages required by React and Vite.

### 4. Start your React application

Run the development server:

```bash
npm run dev
```

Open the URL displayed in your terminal, usually:

```text
http://localhost:5173/
```

You should now see your React welcome page!

### 5. Understand the frontend structure

Your frontend folder should look something like this:

```text
frontend/
│
├── public/
├── src/
│   ├── assets/
│   ├── App.jsx
│   ├── App.css
│   ├── index.css
│   └── main.jsx
│
├── index.html
├── package.json
└── vite.config.js
```

**Important files:**

- `App.jsx`: Your main React component.
- `App.css`: Styling for your application.
- `main.jsx`: Entry point that renders React.
- `index.html`: Main HTML page.
- `package.json`: Project dependencies and scripts.
- `vite.config.js`: Vite configuration.

### 6. Build your frontend

When you are ready to prepare your application for production, run:

```bash
npm run build
```

Vite creates a production-ready version of your frontend inside the `dist/` folder.

### 7. Git: Don't forget your frontend!

Your frontend and backend belong to the same Git repository.

Make sure your `.gitignore` includes:

```text
.venv/
node_modules/
dist/
.env
```

Commit your changes:

```bash
git add .
git commit -m "Set up React frontend with Vite"
git push
```

---

### Remember: Your Essential React Commands

| Command | What it does |
|---|---|
| `npm create vite@latest` | Creates a React project |
| `npm install` | Installs dependencies |
| `npm run dev` | Starts development server |
| `npm run build` | Builds production files |
| `npm run preview` | Previews production build |

### The Golden Rule

**Install Node.js → Create Frontend → Install Dependencies → Run → Develop → Build.**

That's it! You now have a React frontend and a Django backend in the same project.

Your development environment is ready for full-stack development!