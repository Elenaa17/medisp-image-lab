# HOW TO: Get Started with Git
**Reading time: approximately 3 minutes**

### What is Git?
Git is a tool that helps you track changes in your files and projects. Think of it as a save-history system: you can see what changed, when it changed, and return to an earlier version if needed.

### 1. Install Git
Download and install Git from:

https://git-scm.com/

Open your terminal (Command Prompt, PowerShell or Terminal).

### 2. Set up your identity

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

### 3. Start a Git project

Navigate to your project folder and run:

```bash
git init
```

This creates a Git repository.

### 4. Check what's changed

```bash
git status
```

Shows which files are new, modified or ready to be saved.

### 5. Prepare your changes

```bash
git add .
```

The dot means all changes in the current project folder.

### 6. Save your changes (Commit)

```bash
git commit -m "Initial project setup"
```

A commit is a saved checkpoint with a message describing what changed.

### 7. Check your history

```bash
git log
```

Displays your previous commits.

### 8. Work with a Remote Repository

A remote repository is an online copy of your project, usually hosted on GitHub.

Connect your local project to a remote repository:

```bash
git remote add origin https://github.com/USERNAME/REPOSITORY.git
```

Upload your project:

```bash
git push -u origin master
```

For everyday collaboration:

- `git pull` – Download the latest remote changes.
- `git push` – Upload your local commits.

---

### 9. Working with Branches: Your Everyday Workflow

Branches allow you to work on new features or fixes without directly changing the main project.

**Example: You want to develop a new feature.**

**Step 1 – Start from the latest master**

```bash
git checkout master
git pull origin master
```

Make sure your local master branch is up to date.

**Step 2 – Create and switch to a new branch**

```bash
git checkout -b feature/my-new-feature
```

This creates a new branch based on master and switches you to it.

**Step 3 – Make your changes**

Edit your files as needed.

See what you have changed:

```bash
git status
git diff
```

- `git status` shows which files have changed.
- `git diff` shows the actual changes in your files.

**Step 4 – Commit your changes**

```bash
git add .
git commit -m "Add my new feature"
```

Your changes are now saved in your local branch.

**Step 5 – Push your branch to the remote repository**

```bash
git push -u origin feature/my-new-feature
```

Your branch is now available on the remote repository.

**Step 6 – Merge your branch into master**

The usual collaborative approach is to open a Pull Request (PR) on GitHub, review the changes and merge the feature branch into master.

Alternatively, you can merge locally:

```bash
git checkout master
git pull origin master
git merge feature/my-new-feature
git push origin master
```

Your feature is now part of master.

**Step 7 – Clean up (optional)**

After merging, you can delete your local feature branch:

```bash
git branch -d feature/my-new-feature
```

---

### Remember: Your Essential Git Commands

| Command | What it does |
|---|---|
| `git status` | Checks what changed |
| `git diff` | Shows actual file changes |
| `git checkout -b` | Creates and switches to a branch |
| `git add .` | Prepares changes |
| `git commit` | Saves a checkpoint |
| `git pull` | Downloads remote changes |
| `git push` | Uploads your changes |
| `git merge` | Combines branches |

### The Golden Rule

**Pull → Branch → Change → Check → Add → Commit → Push → Merge.**

That's it! You now understand the basic Git workflow used in everyday development.