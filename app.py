"""
app.py
------
Main Flask application for "AI Career Growth with Skill Gap Detection".

This file wires together:
    - User authentication (register / login / logout)
    - Profile management
    - Skill input (add / delete skills)
    - AI-based skill gap detection (models/skill_detector.py)
    - Learning roadmap generation (models/roadmap.py)
    - Course recommendations
    - Dashboard statistics

Database: SQLite (database/career.db)
Run locally with:  python app.py
"""

import csv
import os
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, session, flash

from models.skill_detector import detect_skill_gap
from models.roadmap import generate_roadmap
from utils.helpers import get_db_connection, login_required, is_valid_email, DB_PATH, BASE_DIR

from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Secret key is required for Flask sessions & flash messages.
# In production (Render) set this via an environment variable instead
# of hard-coding it.
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

DATA_DIR = os.path.join(BASE_DIR, "data")


# ---------------------------------------------------------------------------
# DATABASE SETUP
# ---------------------------------------------------------------------------
def init_db():
    """
    Create all required tables if they do not already exist, then seed
    the skills / careers / career_skills / courses tables from the CSV
    files in /data (only if those tables are currently empty).
    This function is safe to call every time the app starts.
    """
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db_connection()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            college TEXT,
            department TEXT,
            target_career TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS careers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS user_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (skill_id) REFERENCES skills (id) ON DELETE CASCADE,
            UNIQUE(user_id, skill_id)
        );

        CREATE TABLE IF NOT EXISTS career_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            career_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            FOREIGN KEY (career_id) REFERENCES careers (id) ON DELETE CASCADE,
            FOREIGN KEY (skill_id) REFERENCES skills (id) ON DELETE CASCADE,
            UNIQUE(career_id, skill_id)
        );

        CREATE TABLE IF NOT EXISTS roadmap (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            week_number INTEGER NOT NULL,
            topic TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_name TEXT NOT NULL,
            course_name TEXT NOT NULL,
            platform TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            duration TEXT NOT NULL,
            link TEXT NOT NULL
        );
        """
    )
    conn.commit()

    # --- Seed skills ---
    if cur.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0:
        with open(os.path.join(DATA_DIR, "skills.csv"), newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cur.execute(
                    "INSERT OR IGNORE INTO skills (name) VALUES (?)", (row["name"].strip(),)
                )
        conn.commit()

    # --- Seed careers ---
    if cur.execute("SELECT COUNT(*) FROM careers").fetchone()[0] == 0:
        with open(os.path.join(DATA_DIR, "careers.csv"), newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cur.execute(
                    "INSERT OR IGNORE INTO careers (name) VALUES (?)", (row["name"].strip(),)
                )
        conn.commit()

    # --- Seed career_skills mapping ---
    if cur.execute("SELECT COUNT(*) FROM career_skills").fetchone()[0] == 0:
        with open(os.path.join(DATA_DIR, "career_skills.csv"), newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                career_row = cur.execute(
                    "SELECT id FROM careers WHERE name = ?", (row["career_name"].strip(),)
                ).fetchone()
                skill_row = cur.execute(
                    "SELECT id FROM skills WHERE name = ?", (row["skill_name"].strip(),)
                ).fetchone()
                if career_row and skill_row:
                    cur.execute(
                        "INSERT OR IGNORE INTO career_skills (career_id, skill_id) VALUES (?, ?)",
                        (career_row["id"], skill_row["id"]),
                    )
        conn.commit()

    # --- Seed courses ---
    if cur.execute("SELECT COUNT(*) FROM courses").fetchone()[0] == 0:
        with open(os.path.join(DATA_DIR, "courses.csv"), newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cur.execute(
                    """INSERT INTO courses (skill_name, course_name, platform, difficulty, duration, link)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        row["skill_name"].strip(),
                        row["course_name"].strip(),
                        row["platform"].strip(),
                        row["difficulty"].strip(),
                        row["duration"].strip(),
                        row["link"].strip(),
                    ),
                )
        conn.commit()

    conn.close()


# ---------------------------------------------------------------------------
# HELPER QUERIES
# ---------------------------------------------------------------------------
def get_user_skills(conn, user_id):
    """Return a list of skill names the given user currently has."""
    rows = conn.execute(
        """SELECT s.name FROM skills s
           JOIN user_skills us ON us.skill_id = s.id
           WHERE us.user_id = ?
           ORDER BY s.name""",
        (user_id,),
    ).fetchall()
    return [r["name"] for r in rows]


def get_required_skills(conn, career_name):
    """Return the list of required skill names for a given career."""
    rows = conn.execute(
        """SELECT s.name FROM skills s
           JOIN career_skills cs ON cs.skill_id = s.id
           JOIN careers c ON c.id = cs.career_id
           WHERE c.name = ?
           ORDER BY cs.id""",
        (career_name,),
    ).fetchall()
    return [r["name"] for r in rows]


def get_current_user(conn):
    """Return the full user row for the logged-in user, or None."""
    if "user_id" not in session:
        return None
    return conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()


# ---------------------------------------------------------------------------
# ROUTES: STATIC / HOME
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    """Public landing page."""
    return render_template("index.html")


# ---------------------------------------------------------------------------
# ROUTES: AUTHENTICATION
# ---------------------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # --- Server-side form validation ---
        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))
        if not is_valid_email(email):
            flash("Please enter a valid email address.", "danger")
            return redirect(url_for("register"))
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return redirect(url_for("register"))
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        conn = get_db_connection()
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            conn.close()
            flash("An account with this email already exists.", "danger")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password),
        )
        conn.commit()
        conn.close()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return redirect(url_for("login"))

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user is None or not check_password_hash(user["password"], password):
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

        # Store minimal identifying info in the session.
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        flash(f"Welcome back, {user['name']}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# ROUTES: DASHBOARD
# ---------------------------------------------------------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db_connection()
    user = get_current_user(conn)
    user_skills = get_user_skills(conn, user["id"])

    matched_skills, missing_skills, completion_pct, readiness_score = [], [], 0, 0
    if user["target_career"]:
        required_skills = get_required_skills(conn, user["target_career"])
        result = detect_skill_gap(user_skills, required_skills)
        matched_skills = result["matched_skills"]
        missing_skills = result["missing_skills"]
        completion_pct = result["completion_pct"]
        readiness_score = result["readiness_score"]

    careers = conn.execute("SELECT name FROM careers ORDER BY name").fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        user=user,
        total_skills=len(user_skills),
        matched_count=len(matched_skills),
        missing_count=len(missing_skills),
        completion_pct=completion_pct,
        readiness_score=readiness_score,
        careers=[c["name"] for c in careers],
    )


# ---------------------------------------------------------------------------
# ROUTES: PROFILE
# ---------------------------------------------------------------------------
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    conn = get_db_connection()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        college = request.form.get("college", "").strip()
        department = request.form.get("department", "").strip()
        target_career = request.form.get("target_career", "").strip()

        if not name:
            flash("Name cannot be empty.", "danger")
            conn.close()
            return redirect(url_for("profile"))

        conn.execute(
            """UPDATE users SET name = ?, college = ?, department = ?, target_career = ?
               WHERE id = ?""",
            (name, college, department, target_career, session["user_id"]),
        )
        conn.commit()
        session["user_name"] = name
        conn.close()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile"))

    user = get_current_user(conn)
    careers = conn.execute("SELECT name FROM careers ORDER BY name").fetchall()
    conn.close()

    return render_template("profile.html", user=user, careers=[c["name"] for c in careers])


# ---------------------------------------------------------------------------
# ROUTES: SKILL INPUT
# ---------------------------------------------------------------------------
@app.route("/skills", methods=["GET", "POST"])
@login_required
def skills():
    conn = get_db_connection()

    if request.method == "POST":
        # Skill can come from the dropdown OR be manually typed.
        skill_name = request.form.get("skill_dropdown", "").strip()
        manual_skill = request.form.get("skill_manual", "").strip()
        final_skill = manual_skill if manual_skill else skill_name

        if not final_skill:
            flash("Please select or type a skill to add.", "danger")
            conn.close()
            return redirect(url_for("skills"))

        # Ensure the skill exists in the master skills table (if it is a
        # brand-new manually typed skill, we add it so it becomes
        # available in the dropdown for next time too).
        conn.execute("INSERT OR IGNORE INTO skills (name) VALUES (?)", (final_skill,))
        conn.commit()
        skill_row = conn.execute(
            "SELECT id FROM skills WHERE name = ?", (final_skill,)
        ).fetchone()

        # Prevent duplicate skills for the same user.
        already_has = conn.execute(
            "SELECT id FROM user_skills WHERE user_id = ? AND skill_id = ?",
            (session["user_id"], skill_row["id"]),
        ).fetchone()

        if already_has:
            flash(f'"{final_skill}" is already in your skill list.', "warning")
        else:
            conn.execute(
                "INSERT INTO user_skills (user_id, skill_id) VALUES (?, ?)",
                (session["user_id"], skill_row["id"]),
            )
            conn.commit()
            flash(f'"{final_skill}" added to your skills.', "success")

        conn.close()
        return redirect(url_for("skills"))

    # GET request: show current skills + dropdown of all master skills.
    user_skills_rows = conn.execute(
        """SELECT s.id, s.name FROM skills s
           JOIN user_skills us ON us.skill_id = s.id
           WHERE us.user_id = ?
           ORDER BY s.name""",
        (session["user_id"],),
    ).fetchall()
    all_skills_rows = conn.execute("SELECT name FROM skills ORDER BY name").fetchall()
    conn.close()

    return render_template(
        "skills.html",
        user_skills=user_skills_rows,
        all_skills=[s["name"] for s in all_skills_rows],
    )


@app.route("/skills/delete/<int:skill_id>", methods=["POST"])
@login_required
def delete_skill(skill_id):
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM user_skills WHERE user_id = ? AND skill_id = ?",
        (session["user_id"], skill_id),
    )
    conn.commit()
    conn.close()
    flash("Skill removed.", "info")
    return redirect(url_for("skills"))


# ---------------------------------------------------------------------------
# ROUTES: SKILL GAP ANALYSIS
# ---------------------------------------------------------------------------
@app.route("/skill-gap", methods=["GET", "POST"])
@login_required
def skill_gap():
    conn = get_db_connection()
    user = get_current_user(conn)
    careers = conn.execute("SELECT name FROM careers ORDER BY name").fetchall()

    if request.method == "POST":
        target_career = request.form.get("target_career", "").strip()
        if not target_career:
            flash("Please select a target career.", "danger")
            conn.close()
            return redirect(url_for("skill_gap"))

        # Save the chosen career to the user's profile.
        conn.execute(
            "UPDATE users SET target_career = ? WHERE id = ?", (target_career, user["id"])
        )
        conn.commit()

        user_skills = get_user_skills(conn, user["id"])
        required_skills = get_required_skills(conn, target_career)
        result = detect_skill_gap(user_skills, required_skills)

        # Generate and persist a fresh roadmap based on the missing skills.
        conn.execute("DELETE FROM roadmap WHERE user_id = ?", (user["id"],))
        roadmap_weeks = generate_roadmap(result["missing_skills"])
        for week in roadmap_weeks:
            conn.execute(
                "INSERT INTO roadmap (user_id, week_number, topic) VALUES (?, ?, ?)",
                (user["id"], week["week_number"], week["topic"]),
            )
        conn.commit()
        conn.close()

        return redirect(url_for("result"))

    conn.close()
    return render_template("skill_gap.html", user=user, careers=[c["name"] for c in careers])


@app.route("/result")
@login_required
def result():
    """Full report page: matched/missing skills, readiness score, roadmap & courses."""
    conn = get_db_connection()
    user = get_current_user(conn)

    if not user["target_career"]:
        conn.close()
        flash("Please select a target career first.", "warning")
        return redirect(url_for("skill_gap"))

    user_skills = get_user_skills(conn, user["id"])
    required_skills = get_required_skills(conn, user["target_career"])
    result_data = detect_skill_gap(user_skills, required_skills)

    roadmap_rows = conn.execute(
        "SELECT week_number, topic FROM roadmap WHERE user_id = ? ORDER BY week_number",
        (user["id"],),
    ).fetchall()

    # Recommend courses for each missing skill (max 2 per skill to keep it concise).
    course_rows = []
    for skill in result_data["missing_skills"]:
        rows = conn.execute(
            "SELECT * FROM courses WHERE skill_name = ? LIMIT 2", (skill,)
        ).fetchall()
        course_rows.extend(rows)
    conn.close()

    return render_template(
        "result.html",
        user=user,
        matched_skills=result_data["matched_skills"],
        missing_skills=result_data["missing_skills"],
        completion_pct=result_data["completion_pct"],
        readiness_score=result_data["readiness_score"],
        roadmap=roadmap_rows,
        courses=course_rows,
    )


# ---------------------------------------------------------------------------
# ROUTES: ROADMAP & COURSES (standalone pages, reused from nav bar)
# ---------------------------------------------------------------------------
@app.route("/roadmap")
@login_required
def roadmap_page():
    conn = get_db_connection()
    user = get_current_user(conn)
    roadmap_rows = conn.execute(
        "SELECT week_number, topic FROM roadmap WHERE user_id = ? ORDER BY week_number",
        (user["id"],),
    ).fetchall()
    conn.close()

    if not roadmap_rows:
        flash("No roadmap yet. Run a skill gap analysis first.", "info")
        return redirect(url_for("skill_gap"))

    return render_template("roadmap.html", roadmap=roadmap_rows, user=user)


@app.route("/courses")
@login_required
def courses_page():
    conn = get_db_connection()
    user = get_current_user(conn)

    if not user["target_career"]:
        conn.close()
        flash("Please select a target career first.", "warning")
        return redirect(url_for("skill_gap"))

    user_skills = get_user_skills(conn, user["id"])
    required_skills = get_required_skills(conn, user["target_career"])
    result_data = detect_skill_gap(user_skills, required_skills)

    course_rows = []
    for skill in result_data["missing_skills"]:
        rows = conn.execute("SELECT * FROM courses WHERE skill_name = ?", (skill,)).fetchall()
        course_rows.extend(rows)
    conn.close()

    return render_template("courses.html", courses=course_rows, user=user)


# ---------------------------------------------------------------------------
# ERROR HANDLERS
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500


# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------
# Initialise the database as soon as the module is imported. This runs
# both when using `python app.py` locally and when Render's WSGI server
# (gunicorn) imports this module directly.
init_db()

if __name__ == "__main__":
    # debug=True is fine for local development; Render will use gunicorn
    # (see Procfile) which ignores this block entirely.
    app.run(debug=True)
