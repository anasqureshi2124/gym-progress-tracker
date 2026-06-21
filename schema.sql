CREATE TABLE IF NOT EXISTS Workouts (
    workout_id INTEGER PRIMARY KEY AUTOINCREMENT,
    exercise_name TEXT NOT NULL,
    sets INTEGER NOT NULL,
    reps INTEGER NOT NULL,
    weight_lifted REAL NOT NULL,
    workout_date TEXT NOT NULL,
    duration INTEGER NOT NULL
);
