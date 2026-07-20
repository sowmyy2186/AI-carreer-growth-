# Project Documentation
## AI Career Growth with Skill Gap Detection

---

## 1. Abstract

Students and early-career job seekers often struggle to identify exactly
which skills they lack for a target job role, and how to plan their
learning in a structured way. "AI Career Growth with Skill Gap Detection"
is a full-stack web application that solves this by letting a user record
their current skills, choose a target career, and instantly receive a
rule-based skill gap analysis: matched skills, missing skills, a
completion percentage, and an overall career readiness score. The system
then auto-generates a week-by-week learning roadmap and recommends free
courses for each missing skill. The application is built with Flask
(Python), vanilla HTML/CSS/JavaScript, and SQLite, and is deployable on
Render — making it a complete, low-cost, dependency-light final-year
engineering project.

## 2. Problem Statement

Career preparation resources are scattered and generic: students receive
one-size-fits-all advice ("learn Python", "learn SQL") without a clear
picture of which specific skills their *chosen* career actually demands,
how far along they already are, or what order to learn things in. There
is no lightweight, self-contained tool that combines skill tracking,
gap analysis, and a personalized study plan in one place without relying
on paid AI services.

## 3. Objectives

1. Allow users to register, log in, and maintain a profile with their
   current skills and target career.
2. Maintain a structured database of careers and the skills each one requires.
3. Implement a comparison algorithm that computes matched skills, missing
   skills, completion percentage, and a career readiness score.
4. Automatically generate a week-by-week learning roadmap from the
   missing skills.
5. Recommend free learning resources for each missing skill.
6. Present all of this through a clean, responsive, dashboard-driven UI.
7. Package the project so it runs locally with zero configuration and
   deploys to Render with minimal setup.

## 4. Modules

| Module | Description |
|--------|--------------|
| Authentication | Register, login, logout, session-based auth, password hashing |
| Profile Management | Update name, college, department, target career |
| Skill Input | Add/delete skills via dropdown or manual entry, duplicate prevention |
| Career Selection | 10 predefined tech careers with defined required-skill sets |
| Skill Gap Detection | Rule-based comparison engine (models/skill_detector.py) |
| Roadmap Generation | Converts missing skills into a week-by-week plan (models/roadmap.py) |
| Course Recommendation | Maps each skill to curated free courses |
| Dashboard | Stats cards, progress bar, Chart.js doughnut chart, quick navigation |

## 5. System Architecture

```
                 ┌───────────────────────┐
                 │        Browser         │
                 │  HTML / CSS / JS (UI)  │
                 └───────────┬───────────┘
                             │ HTTP (GET/POST)
                             ▼
                 ┌───────────────────────┐
                 │      Flask App         │
                 │        (app.py)        │
                 │  Routes / Sessions /   │
                 │  Flash Messages        │
                 └───────────┬───────────┘
                             │
             ┌───────────────┼────────────────┐
             ▼               ▼                ▼
   ┌──────────────┐ ┌─────────────────┐ ┌───────────────┐
   │ models/       │ │ models/          │ │ utils/         │
   │ skill_detector│ │ roadmap.py       │ │ helpers.py     │
   │ .py (AI logic)│ │ (plan generator) │ │ (DB & auth)    │
   └──────────────┘ └─────────────────┘ └───────────────┘
                             │
                             ▼
                 ┌───────────────────────┐
                 │   SQLite Database      │
                 │   (database/career.db) │
                 │   users, skills,        │
                 │   careers, user_skills, │
                 │   career_skills,        │
                 │   roadmap, courses      │
                 └───────────────────────┘
```

## 6. Data Flow Diagram (Level 1)

```
[User] --(skills, target career)--> [Skill Input / Career Selection]
                                            │
                                            ▼
                              [Skill Gap Detection Engine]
                                            │
                   ┌────────────────────────┼─────────────────────────┐
                   ▼                        ▼                         ▼
          [Matched Skills]          [Missing Skills]         [Readiness Score]
                                            │
                                            ▼
                                [Roadmap Generator]
                                            │
                                            ▼
                              [Course Recommendation]
                                            │
                                            ▼
                                [Dashboard / Report UI]
```

## 7. ER Diagram (textual)

```
users (1) ────────< user_skills >──────── (1) skills
  │                                              │
  │                                              │
  │            careers (1) ────< career_skills >─┘
  │                 
  └──────────< roadmap

courses (standalone, referenced by skill_name)
```

- One **user** can have many **skills** (via `user_skills`).
- One **career** requires many **skills** (via `career_skills`).
- One **user** has many **roadmap** entries (their personalized weekly plan).
- **courses** are looked up by `skill_name` to recommend resources for
  any missing skill.

## 8. Technology Stack

- **Frontend:** HTML5, CSS3 (Flexbox & Grid, no framework), vanilla JavaScript, Chart.js
- **Backend:** Python 3, Flask (routing, sessions, Jinja templating, flash messages)
- **Database:** SQLite (via Python's built-in `sqlite3` module)
- **Auth Security:** Werkzeug password hashing (`generate_password_hash` / `check_password_hash`)
- **Development:** VS Code
- **Version Control:** Git & GitHub
- **Deployment:** Render (gunicorn WSGI server)

## 9. Advantages

- No paid APIs or heavy frameworks — easy to explain and defend in a viva.
- Transparent, explainable "AI" logic (rule-based set comparison) instead
  of a black-box model.
- Fully responsive UI that works on mobile and desktop.
- Modular codebase (`models/`, `utils/`) that is easy to extend.
- Zero-cost deployment path via Render's free tier.

## 10. Future Scope

- Replace the rule-based comparison with a machine-learning model trained
  on real job postings to weight skills by market demand.
- Add resume parsing to auto-extract a user's current skills.
- Integrate real course APIs (e.g. YouTube Data API, Coursera API) for
  live course recommendations.
- Add persistent cloud storage (PostgreSQL) for production deployments.
- Add gamification (badges, streaks) to increase learning engagement.
- Add an admin panel to manage careers, skills, and courses without
  editing CSV files directly.

## 11. Conclusion

"AI Career Growth with Skill Gap Detection" demonstrates a complete,
practical application of full-stack web development principles — from
database design and backend logic to responsive frontend design — while
solving a genuine problem students face when planning their careers. Its
lightweight, dependency-free stack makes it straightforward to run,
understand, extend, and deploy, making it well suited as a final-year
engineering mini project.
