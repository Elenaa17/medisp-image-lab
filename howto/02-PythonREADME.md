# HOW TO: Create a Virtual Environment in Python
**Reading time: 2–3 minutes**

### What is a Virtual Environment?

A Python virtual environment (virtualenv) is an isolated workspace for your Python project.

It allows you to install packages and dependencies for one project without affecting other Python projects on your computer.

Think of it as having a separate toolbox for every project.

### 1. Check that Python is installed

Open your terminal and run:

```bash
python --version
```

If that doesn't work, try:

```bash
python3 --version
```

### 2. Navigate to your project folder

```bash
cd my-project
```

If you haven't created the folder yet:

```bash
mkdir my-project
cd my-project
```

### 3. Create a virtual environment

Run:

```bash
python -m venv .venv
```

On some systems, use:

```bash
python3 -m venv .venv
```

This creates a `.venv` folder containing your isolated Python environment.

### 4. Activate the virtual environment

**Windows (Command Prompt):**

```bash
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**

```bash
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Once activated, you should see `(.venv)` at the beginning of your terminal prompt.

### 5. Install Python packages

You can now install packages specifically for this project.

For example:

```bash
pip install requests
```

Check installed packages:

```bash
pip list
```

### 6. Save your dependencies

Create a requirements file:

```bash
pip freeze > requirements.txt
```

This records the installed packages and their versions.

Another developer can install the same dependencies using:

```bash
pip install -r requirements.txt
```

### 7. Deactivate the environment

When you're finished working:

```bash
deactivate
```

Your terminal returns to the system's normal Python environment.

---

### Remember: Your Essential Commands

| Command | What it does |
|---|---|
| `python -m venv .venv` | Creates an environment |
| `source .venv/bin/activate` | Activates (macOS/Linux) |
| `.venv\Scripts\activate` | Activates (Windows CMD) |
| `pip install package` | Installs a package |
| `pip freeze > requirements.txt` | Saves dependencies |
| `pip install -r requirements.txt` | Installs saved dependencies |
| `deactivate` | Exits the environment |

### The Golden Rules

- Create one virtual environment per project.
- Always activate it before installing packages or running your project.
- Add `.venv/` to your `.gitignore` file. Never commit your virtual environment to Git.
- Keep `requirements.txt` in your repository so others can reproduce your environment.

**That's it!** You now have an isolated Python workspace, ready for development.