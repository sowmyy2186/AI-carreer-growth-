# AI Career Growth with Skill Gap Detection

A full-stack web application that helps students identify missing skills
for their desired tech career and generates a personalized, week-by-week
learning roadmap — built entirely with **HTML, CSS, JavaScript, Python (Flask)
and SQLite**. No paid APIs, no JS/CSS frameworks.

---

## 1. Features

- User authentication (Register / Login / Logout) with hashed passwords & sessions
- Profile management (name, college, department, target career)
- Skill input: add skills from a dropdown or type your own, delete skills, duplicate prevention
- AI-style skill gap detection: matched skills, missing skills, completion %, career readiness score
- Automatically generated learning roadmap (week-by-week)
- Free course recommendations for every missing skill
- Dashboard with stats, a progress bar and a Chart.js doughnut chart
- Fully responsive, modern UI (pure CSS — no Bootstrap/Tailwind)

---

## 2. Tech Stack

| Layer        | Technology                  |
|--------------|------------------------------|
| Frontend     | HTML5, CSS3, JavaScript (vanilla) |
| Backend      | Python 3, Flask              |
| Database     | SQLite                       |
| Charts       | Chart.js (via CDN)           |
| Deployment   | Render                       |
| Version Control | Git & GitHub              |

---

## 3. Folder Structure

```
AI-Career-Growth/
│
├── app.py                  # Main Flask application (all routes)
├── requirements.txt         # Python dependencies
├── Procfile                 # Tells Render how to run the app (gunicorn)
├── runtime.txt               # Pins the Python version for Render
├── README.md                 # You are here
│
├── database/
│   └── career.db             # SQLite database (auto-created on first run)
│
├── static/
│   ├── css/
│   │   └── style.css         # All styling (no framework)
│   ├── js/
│   │   └── script.js         # Form validation & interactive UI
│   └── images/               # Put logo/banner images here if you add any
│
├── templates/
│   ├── layout.html           # Shared navbar/footer/flash layout
│   ├── index.html            # Landing page
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── skills.html            # Add/delete skills
│   ├── skill_gap.html         # Choose target career + trigger analysis
│   ├── result.html            # Full skill-gap report
│   ├── roadmap.html           # Dedicated roadmap timeline page
│   ├── courses.html           # Dedicated course recommendations page
│   ├── 404.html
│   └── 500.html
│
├── data/
│   ├── skills.csv             # Master list of skills (seeds the DB)
│   ├── careers.csv            # 10 predefined careers (seeds the DB)
│   ├── career_skills.csv      # Which skills each career requires
│   └── courses.csv            # Free course recommendations per skill
│
├── models/
│   ├── skill_detector.py      # Core AI logic: matched/missing/readiness
│   └── roadmap.py             # Turns missing skills into a week-by-week plan
│
├── utils/
│   └── helpers.py             # DB connection helper + login_required decorator
│
└── instance/                  # Reserved for Flask instance-specific config
```

---

## 4. Database Schema (SQLite)

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    college TEXT,
    department TEXT,
    target_career TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE careers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE user_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (skill_id) REFERENCES skills (id),
    UNIQUE(user_id, skill_id)
);

CREATE TABLE career_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    career_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    FOREIGN KEY (career_id) REFERENCES careers (id),
    FOREIGN KEY (skill_id) REFERENCES skills (id),
    UNIQUE(career_id, skill_id)
);

CREATE TABLE roadmap (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    week_number INTEGER NOT NULL,
    topic TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

CREATE TABLE courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_name TEXT NOT NULL,
    course_name TEXT NOT NULL,
    platform TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    duration TEXT NOT NULL,
    link TEXT NOT NULL
);
```

The database and all seed data (skills, careers, career-skill mapping,
courses) are created **automatically** the first time you run `app.py` —
you do not need to run any SQL manually.

---

## 5. Running Locally (Step-by-Step for Beginners)

### Step 1 — Install Python
Make sure Python 3.10+ is installed: run `python --version` in your terminal.

### Step 2 — Open the project in VS Code
Open the `AI-Career-Growth` folder in VS Code (`File > Open Folder`).

### Step 3 — Create a virtual environment (recommended)
```bash
python -m venv venv
```
Activate it:
- Windows: `venv\Scripts\activate`
- Mac/Linux: `source venv/bin/activate`

### Step 4 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Run the app
```bash
python app.py
```
You should see something like:
```
* Running on http://127.0.0.1:5000
```

### Step 6 — Open in your browser
Go to **http://127.0.0.1:5000**. The SQLite database (`database/career.db`)
is created and seeded automatically on this first run.

### Step 7 — Test the flow
1. Click **Register**, create an account.
2. Log in.
3. Go to **Skills** and add a few skills (e.g. Python, SQL, Excel).
4. Go to **Skill Gap**, pick a target career (e.g. Data Scientist), click **Analyze**.
5. View your report, roadmap, and recommended courses.

### Common Mistakes
- **"ModuleNotFoundError: No module named flask"** → you forgot to activate
  the virtual environment or run `pip install -r requirements.txt`.
- **Blank/old styling in the browser** → hard-refresh with `Ctrl+Shift+R`
  (browsers cache CSS aggressively).
- **"database is locked"** → close any other program (like DB Browser for
  SQLite) that has `career.db` open, then retry.
- **Port already in use** → another Flask app is running; stop it or run
  `app.run(debug=True, port=5001)`.

---

## 6. Pushing to GitHub

```bash
git init
git add .
git commit -m "Initial commit - AI Career Growth project"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git push -u origin main
```

---

## 7. Deploying on Render

1. Push your project to GitHub (see above).
2. Go to [render.com](https://render.com) and sign in.
3. Click **New +** → **Web Service**.
4. Connect your GitHub repository.
5. Configure the service:
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
6. Add an environment variable:
   - `SECRET_KEY` = any long random string (used for Flask sessions)
7. Click **Create Web Service**. Render will build and deploy automatically.
8. Once deployed, your app will be live at `https://<your-app-name>.onrender.com`.

**Note on the database:** Render's free tier has an ephemeral filesystem,
so `career.db` resets on every redeploy/restart. This is expected for a
mini-project demo. For persistent storage in production, you'd attach a
Render Disk or migrate to a managed database — out of scope for this project.

---

## 8. Credits

Built as a final-year engineering mini project demonstrating full-stack
web development, basic AI-style logic (rule-based skill matching), and
cloud deployment — without relying on any paid third-party APIs.
