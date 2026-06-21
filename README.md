# Gym Progress Tracker

A Flask app for tracking gym workouts with a local SQLite database.

## Setup

```powershell
pip install -r requirements.txt
python app.py
```

Open:

```text
http://127.0.0.1:5000/
```

## Pages

- `/` - Dashboard with workout stats from saved data
- `/workouts` - Add a workout
- `/workout-history` - View saved workouts

The app creates `gym_tracker.db` automatically when it starts.
