# SMART SCHOOL AI — Smart Government School Development & Decision-Making Agent
*Intelligent Decisions. Better Schools. Brighter Futures.*

A Flask + SQLite + Pandas decision-support app. A deterministic, explainable, rule-based Python agent analyses school data, detects problems, scores priorities, recommends solutions and budgets. **All data is fictional sample data; costs are illustrative, not official. Nothing is executed automatically — an administrator must approve.**

## Run
**Windows**
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
**macOS**
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```
Open http://127.0.0.1:5000. The DB (`smart_school.db`) and 16 sample schools are created automatically on first launch. Tests: `pip install pytest && python -m pytest tests`.
Charts use Chart.js from a CDN, so the browser needs internet for charts; everything else works offline.

## Modules
Dashboard · AI Decision Center (RUN AI ANALYSIS) · School Assessment (add/edit/delete/search/filter/CSV import-export) · Infrastructure · Student Performance · Teachers & Staff · Budget Planner (editable allocation, approve) · SchoolAI Assistant (keyword-intent chatbot over the DB and agent; no LLM needed) · Reports (PDF/CSV) · Settings (DB status, reset sample data).

## Agent
`data_collector` (perceive) → `data_analyzer` (normalise, ratios) → `problem_detector` (rules) → `priority_engine` → `recommendation_engine` → `budget_optimizer` → `decision_agent` (orchestrator, stores history).
Priority = 0.35·Severity + 0.25·Students affected (normalised 0–500→0–100) + 0.20·Urgency + 0.20·School condition. Levels: Critical ≥75, High ≥55, Medium ≥40, else Low. Budget: greedy by priority, never exceeds total.

## Structure
`app.py` (all routes), `config.py`, `database/`, `agent/`, `templates/`, `static/`, `tests/`, `screenshots/`, `project_report/`.

## Publish to GitHub
`git init && git add . && git commit -m "Initial commit"` → create an empty repo on github.com → `git remote add origin <your-repo-url> && git push -u origin main`.
