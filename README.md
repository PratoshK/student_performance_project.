# Student Performance Analytics & Early Warning System (Starter)

This is a **minimal starter project** for your final-year Python + SQL project.

It uses:

- Python 3
- Flask
- SQLite (via SQLAlchemy)

You can upload this project to **GitHub** and then keep adding features:
login system, dashboards, analytics, ML models, etc.

---

## How to Run

1. **Create a virtual environment (optional but recommended)**

```bash
python -m venv venv
venv\Scripts\activate  # on Windows
# or
source venv/bin/activate  # on Linux/macOS
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Initialize the database with demo data**

```bash
python app.py
```

Then open your browser and visit:

- `http://127.0.0.1:5000/init-db`  → creates tables and inserts sample data  
- `http://127.0.0.1:5000/report`   → shows a very simple internal marks report

4. **Extend the Project**

You should now:

- Add proper templates (HTML files) in a `templates/` folder.
- Implement:
  - Login for admin / faculty / students
  - Attendance forms
  - Analytics dashboard
  - At-risk students detection (based on attendance + internal marks)
  - Optional: ML model for prediction

---

## Files

- `app.py` – main Flask application, models and simple routes.
- `requirements.txt` – Python dependencies.
- `student_analytics.db` – will be created automatically (SQLite database).

---

## Next Steps for Your College Project

In your project report, you can describe:

- Problem statement: tracking student performance and early risk detection.
- Database design: tables for students, subjects, attendance, internal marks, etc.
- Algorithms for calculating:
  - Attendance percentage
  - Average internal marks
  - Risk rules (e.g., attendance < 75% or avg marks < 40)
- Screenshots of your UI after you improve it.

Good luck with your project! 🎓
