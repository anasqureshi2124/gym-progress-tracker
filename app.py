import sqlite3
from datetime import date, datetime, timedelta

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

DATABASE = 'gym_tracker.db'


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Workouts (
            workout_id INTEGER PRIMARY KEY AUTOINCREMENT,
            exercise_name TEXT NOT NULL,
            sets INTEGER NOT NULL,
            reps INTEGER NOT NULL,
            weight_lifted REAL NOT NULL,
            workout_date TEXT NOT NULL,
            duration INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_database()


def format_workout_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%d %b %Y")
    except (TypeError, ValueError):
        return value


def get_dashboard_data():
    conn = get_connection()
    cursor = conn.cursor()

    total_workouts = cursor.execute("""
        SELECT COUNT(*) FROM Workouts
    """).fetchone()[0]

    max_weight = cursor.execute("""
        SELECT COALESCE(MAX(weight_lifted), 0) FROM Workouts
    """).fetchone()[0]

    days_active = cursor.execute("""
        SELECT COUNT(DISTINCT workout_date) FROM Workouts
    """).fetchone()[0]

    recent_rows = cursor.execute("""
        SELECT exercise_name, workout_date, duration
        FROM Workouts
        ORDER BY workout_date DESC, workout_id DESC
        LIMIT 5
    """).fetchall()

    workout_counts = {
        row["workout_date"]: row["total"]
        for row in cursor.execute("""
            SELECT workout_date, COUNT(*) AS total
            FROM Workouts
            WHERE workout_date >= date('now', '-6 days')
            GROUP BY workout_date
        """).fetchall()
    }

    weight_averages = {
        row["workout_date"]: row["average_weight"]
        for row in cursor.execute("""
            SELECT workout_date, ROUND(AVG(weight_lifted), 2) AS average_weight
            FROM Workouts
            WHERE workout_date >= date('now', '-6 days')
            GROUP BY workout_date
        """).fetchall()
    }

    conn.close()

    last_seven_days = [date.today() - timedelta(days=offset) for offset in range(6, -1, -1)]
    chart_labels = [day.strftime("%d %b") for day in last_seven_days]
    chart_dates = [day.isoformat() for day in last_seven_days]

    stats = {
        "total_workouts": total_workouts,
        "max_weight": max_weight,
        "days_active": days_active,
        "active_goals": 0
    }

    recent_workouts = [
        {
            "name": row["exercise_name"],
            "date": format_workout_date(row["workout_date"]),
            "duration": f"{row['duration']} min"
        }
        for row in recent_rows
    ]

    return {
        "stats": stats,
        "chart_labels": chart_labels,
        "workout_summary": [workout_counts.get(day, 0) for day in chart_dates],
        "weight_trend": [weight_averages.get(day, 0) for day in chart_dates],
        "recent_workouts": recent_workouts,
    }


# ==========================
# Dashboard Page
# ==========================
@app.route('/')
def dashboard():
    dashboard_data = get_dashboard_data()

    goals = []

    body_stats = {
        "height": "Not added",
        "bmi": "Not added",
        "body_fat": "Not added",
        "muscle_mass": "Not added",
        "water": "Not added"
    }

    return render_template(
        'dashboard.html',
        stats=dashboard_data["stats"],
        chart_labels=dashboard_data["chart_labels"],
        workout_summary=dashboard_data["workout_summary"],
        weight_trend=dashboard_data["weight_trend"],
        recent_workouts=dashboard_data["recent_workouts"],
        goals=goals,
        body_stats=body_stats
    )


# ==========================
# Workout Entry Page
# ==========================
@app.route('/workouts')
def workouts():
    return render_template('workouts.html')


# ==========================
# Save Workout
# ==========================
@app.route('/save_workout', methods=['POST'])
def save_workout():

    try:

        exercise_name = request.form['exercise_name'].strip()
        sets = int(request.form['sets'])
        reps = int(request.form['reps'])
        weight_lifted = float(request.form['weight_lifted'])
        workout_date = request.form['workout_date']
        duration = int(request.form['duration'])

        if not exercise_name or sets <= 0 or reps <= 0 or weight_lifted < 0 or duration <= 0:
            return "Please enter valid workout details.", 400

        conn = get_connection()
        cursor = conn.cursor()

        sql = """
        INSERT INTO Workouts
        (
            exercise_name,
            sets,
            reps,
            weight_lifted,
            workout_date,
            duration
        )
        VALUES (?,?,?,?,?,?)
        """

        cursor.execute(
            sql,
            (
                exercise_name,
                sets,
                reps,
                weight_lifted,
                workout_date,
                duration
            )
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for('workout_history'))

    except Exception as e:
        return f"Database Error: {str(e)}"


# ==========================
# View Saved Workouts
# ==========================
@app.route('/workout-history')
def workout_history():

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                workout_id,
                exercise_name,
                sets,
                reps,
                weight_lifted,
                workout_date,
                duration
            FROM Workouts
            ORDER BY workout_date DESC
        """)

        workouts = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template(
            'workout_history.html',
            workouts=workouts
        )

    except Exception as e:
        return str(e)


if __name__ == '__main__':
    app.run(debug=True)
