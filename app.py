from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "change_this_secret_key"

# --- Database config (uses SQLite for simplicity) ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "student_analytics.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --- Models ---


class Role(db.Model):
    __tablename__ = "roles"
    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(50), nullable=False, unique=True)

    def __repr__(self):
        return f"<Role {self.role_name}>"


class User(db.Model):
    __tablename__ = "users"
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)  # plain text for demo only
    full_name = db.Column(db.String(100), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("roles.role_id"), nullable=False)

    role = db.relationship("Role", backref="users")

    def __repr__(self):
        return f"<User {self.username}>"


class Student(db.Model):
    __tablename__ = "students"
    student_id = db.Column(db.Integer, primary_key=True)
    reg_no = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f"<Student {self.reg_no}>"


class Subject(db.Model):
    __tablename__ = "subjects"
    subject_id = db.Column(db.Integer, primary_key=True)
    subject_code = db.Column(db.String(20), unique=True, nullable=False)
    subject_name = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f"<Subject {self.subject_code}>"


class Attendance(db.Model):
    __tablename__ = "attendance"
    attendance_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.student_id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.subject_id"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(1), nullable=False)  # 'P' or 'A'

    student = db.relationship("Student", backref="attendance_records")
    subject = db.relationship("Subject", backref="attendance_records")


class InternalExam(db.Model):
    __tablename__ = "internal_exams"
    exam_id = db.Column(db.Integer, primary_key=True)
    exam_name = db.Column(db.String(50), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False, default=50)


class InternalMark(db.Model):
    __tablename__ = "internal_marks"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.student_id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.subject_id"), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey("internal_exams.exam_id"), nullable=False)
    marks_obtained = db.Column(db.Integer, nullable=False)

    student = db.relationship("Student", backref="marks")
    subject = db.relationship("Subject", backref="marks")
    exam = db.relationship("InternalExam", backref="marks")


# --- Routes ---


@app.route("/")
def index():
    return "<h2>Student Performance Analytics & Early Warning System</h2>" \
           "<p>This is a minimal starter Flask app. " \
           "Add more routes, templates and logic for your final year project.</p>"


@app.route("/init-db")
def init_db():
    \"\"\"Create tables and insert some demo data.\"\"\"
    db.drop_all()
    db.create_all()

    # Roles
    admin_role = Role(role_name="admin")
    faculty_role = Role(role_name="faculty")
    student_role = Role(role_name="student")
    db.session.add_all([admin_role, faculty_role, student_role])
    db.session.commit()

    # Users
    admin = User(username="admin", password="admin", full_name="Admin User", role_id=admin_role.role_id)
    faculty = User(username="faculty", password="faculty", full_name="Faculty User", role_id=faculty_role.role_id)
    db.session.add_all([admin, faculty])
    db.session.commit()

    # Students
    s1 = Student(reg_no="REG001", name="Alice")
    s2 = Student(reg_no="REG002", name="Bob")
    db.session.add_all([s1, s2])
    db.session.commit()

    # Subjects
    sub1 = Subject(subject_code="CS401", subject_name="Data Analytics")
    sub2 = Subject(subject_code="CS402", subject_name="Database Systems")
    db.session.add_all([sub1, sub2])
    db.session.commit()

    # Exams
    test1 = InternalExam(exam_name="Test 1", max_marks=50)
    test2 = InternalExam(exam_name="Test 2", max_marks=50)
    db.session.add_all([test1, test2])
    db.session.commit()

    # Attendance sample
    today = datetime.today().date()
    records = [
        Attendance(student_id=s1.student_id, subject_id=sub1.subject_id, date=today, status="P"),
        Attendance(student_id=s2.student_id, subject_id=sub1.subject_id, date=today, status="A"),
        Attendance(student_id=s1.student_id, subject_id=sub2.subject_id, date=today, status="P"),
        Attendance(student_id=s2.student_id, subject_id=sub2.subject_id, date=today, status="P"),
    ]
    db.session.add_all(records)

    # Marks sample
    marks_records = [
        InternalMark(student_id=s1.student_id, subject_id=sub1.subject_id, exam_id=test1.exam_id, marks_obtained=42),
        InternalMark(student_id=s2.student_id, subject_id=sub1.subject_id, exam_id=test1.exam_id, marks_obtained=26),
        InternalMark(student_id=s1.student_id, subject_id=sub2.subject_id, exam_id=test1.exam_id, marks_obtained=45),
        InternalMark(student_id=s2.student_id, subject_id=sub2.subject_id, exam_id=test1.exam_id, marks_obtained=30),
    ]
    db.session.add_all(marks_records)

    db.session.commit()
    return "Database initialized with demo data."


@app.route("/report")
def report():
    \"\"\"Very basic example report combining attendance and marks.\"\"\"
    # For demo: just show all students, subjects, avg marks (no attendance calc here)
    results = db.session.query(
        Student.name,
        Student.reg_no,
        Subject.subject_name,
        db.func.avg(InternalMark.marks_obtained).label("avg_marks")
    ).join(InternalMark, InternalMark.student_id == Student.student_id) \
     .join(Subject, Subject.subject_id == InternalMark.subject_id) \
     .group_by(Student.student_id, Subject.subject_id) \
     .all()

    html = ["<h2>Simple Internal Marks Report</h2>", "<ul>"]
    for row in results:
        html.append(
            f"<li>{row.name} ({row.reg_no}) - {row.subject_name}: Avg Marks = {row.avg_marks:.2f}</li>"
        )
    html.append("</ul>")
    html.append("<p>Extend this route to compute attendance percentage and at-risk students.</p>")
    return "\\n".join(html)


if __name__ == "__main__":
    app.run(debug=True)
