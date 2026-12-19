from flask import Flask, render_template, request
import sqlite3
import pickle
from pathlib import Path

app = Flask(__name__)

# Load trained machine learning model
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "learning_model.pkl"

with open(MODEL_PATH, "rb") as file:
    model = pickle.load(file)

# Database connection
def get_db_connection():
    conn = sqlite3.connect(BASE_DIR / "edu_mentor.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create student assessment table
def create_table():
    conn = get_db_connection()
    print("DATABASE FILE:", conn.execute("PRAGMA database_list").fetchall()[0]["file"])

    print("ASSESSMENT COLUMNS:", [
    row["name"] for row in conn.execute("PRAGMA table_info(students)").fetchall()
])

    # Create the students table if it does not exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject TEXT NOT NULL,
            score REAL NOT NULL,
            hours REAL NOT NULL
        )
    """)

    # Get existing column names
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(students)")
    ]
    print("DATABASE COLUMNS:", columns)

    # Add missing columns
    if "attendance" not in columns:
        conn.execute(
            "ALTER TABLE students ADD COLUMN attendance REAL"
        )

    if "assignment_completion" not in columns:
        conn.execute(
            "ALTER TABLE students ADD COLUMN assignment_completion REAL"
        )

    if "learning_level" not in columns:
        conn.execute(
            "ALTER TABLE students ADD COLUMN learning_level TEXT"
        )

    conn.commit()
    conn.close()


# Initialize database
create_table()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        'dashboard.html',
        students=students
    )


@app.route('/student-history')
def student_history():
    conn = get_db_connection()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        'student_history.html',
        students=students
    )

@app.route('/skill-gap')
def skill_gap():
    conn = get_db_connection()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    skills = []

    if students:
        student = students[0]

        skills = [
            {
                "name": "Academic Performance",
                "score": student["score"],
                "status": "Needs Improvement" if student["score"] < 50 else "Good"
            },
            {
                "name": "Attendance",
                "score": student["attendance"] or 0,
                "status": "Needs Improvement" if (student["attendance"] or 0) < 75 else "Good"
            },
            {
                "name": "Assignment Completion",
                "score": student["assignment_completion"] or 0,
                "status": "Needs Improvement" if (student["assignment_completion"] or 0) < 75 else "Good"
            }
        ]

    return render_template(
        'skill_gap.html',
        skills=skills
    )
@app.route('/recommendations')
def recommendations():
    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students ORDER BY id DESC LIMIT 1"
    ).fetchone()

    conn.close()

    recommendations = []

    if student:
        if student["score"] < 50:
            recommendations.append(
                "Revise the subject basics and practice daily."
            )

        if student["hours"] < 2:
            recommendations.append(
                "Increase your daily study time gradually."
            )

        if (student["attendance"] or 0) < 75:
            recommendations.append(
                "Attend classes regularly to improve your learning."
            )

        if (student["assignment_completion"] or 0) < 75:
            recommendations.append(
                "Complete pending assignments and practice exercises."
            )

        if not recommendations:
            recommendations.append(
                "Excellent work! Continue your regular study routine."
            )

    return render_template(
        'recommendations.html',
        student=student,
        recommendations=recommendations
    )

@app.route('/result')
def result():
    return render_template('result.html')

@app.route('/assessment')
def assessment():
    return render_template('learning_assessment.html')

@app.route('/assess', methods=['POST'])
def assess():
    name = request.form.get('name')
    subject = request.form.get('subject')
    score = float(request.form.get('score'))
    hours = float(request.form.get('hours'))
    attendance = float(request.form.get('attendance'))
    assignment_completion = float(
        request.form.get('assignment_completion')
    )

    if (score < 0 or score > 100 or
        hours < 0 or hours > 24 or
        attendance < 0 or attendance > 100 or
        assignment_completion < 0 or assignment_completion > 100):
        return "Invalid input. Please check your values."

    # Save student assessment
    
    # Machine Learning prediction
    prediction = model.predict([[
        score,
        hours,
        attendance,
        assignment_completion
    ]])

    learning_level = prediction[0]
    if learning_level == "Beginner":
      level_color = "orange"
    elif learning_level == "Intermediate":
      level_color = "blue"
    else:
      level_color = "green"

    conn = get_db_connection()
    conn.execute(
            "INSERT INTO students (name, subject, score, hours,attendance, assignment_completion,learning_level) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (name, subject, score, hours, attendance, assignment_completion, learning_level )) 
    conn.commit()
    conn.close()
    

    # Personalized recommendation
    if learning_level == "Beginner":
        recommendation = "Start with basic concepts and practice daily."
    elif learning_level == "Intermediate":
        recommendation = "Improve your understanding through exercises."
    else:
        recommendation = "Try advanced topics and practical projects."

    return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Learning Assessment Result</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            background: #f3f5fb;
            margin: 0;
            padding: 40px;
        }}

        .result-card {{
            max-width: 650px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}

        h1 {{
            color: #263b80;
            text-align: center;
        }}

        .detail {{
            padding: 12px;
            border-bottom: 1px solid #eee;
        }}

        .badge {{
            display: inline-block;
            padding: 8px 18px;
            border-radius: 20px;
            color: white;
            font-weight: bold;
            background: {level_color};
        }}

        .recommendation {{
            background: #eef2ff;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
        }}

        a {{
            display: inline-block;
            margin-top: 20px;
            background: #263b80;
            color: white;
            padding: 12px 20px;
            text-decoration: none;
            border-radius: 8px;
        }}
    </style>
</head>
<body>
    <div class="result-card">
        <h1>Learning Assessment Result</h1>

        <div class="detail">Student: {name}</div>
        <div class="detail">Subject: {subject}</div>
        <div class="detail">Score: {score}%</div>
        <div class="detail">Daily Study Hours: {hours}</div>
        <div class="detail">Attendance: {attendance}%</div>
        <div class="detail">Assignment Completion: {assignment_completion}%</div>

        <div class="detail">
            Predicted Learning Level:
            <span class="badge">{learning_level}</span>
        </div>

        <div class="recommendation">
            <h2>Your Recommendation</h2>
            <p>{recommendation}</p>
        </div>

        <a href="/dashboard">Back to Dashboard</a>
    </div>
</body>
</html>
"""
if __name__ == '__main__':
    app.run(debug=True)