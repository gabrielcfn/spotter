import sqlite3

DEMO_WORKOUTS = (
    (
        "A",
        (
            ("Supino reto", 10, 20),
            ("Crucifixo com halteres", 12, 8),
            ("Tríceps na polia", 12, 15),
        ),
    ),
    (
        "B",
        (
            ("Puxada frontal", 10, 25),
            ("Remada baixa", 12, 20),
            ("Rosca direta", 12, 10),
        ),
    ),
    (
        "C",
        (
            ("Agachamento livre", 10, 20),
            ("Leg press", 12, 40),
            ("Mesa flexora", 12, 15),
        ),
    ),
    (
        "D",
        (
            ("Desenvolvimento", 10, 8),
            ("Elevação lateral", 12, 4),
            ("Abdominal no solo", 15, 0),
        ),
    ),
)


def seed_program(db: sqlite3.Connection, user_id: int, seeded_at: str) -> None:
    if db.execute("SELECT id FROM programs WHERE user_id = ?", (user_id,)).fetchone():
        return
    program_id = db.execute(
        "INSERT INTO programs(user_id, name, is_active, seeded_at) VALUES (?, ?, 1, ?)",
        (user_id, "Programa inicial", seeded_at),
    ).lastrowid
    for position, (name, exercises) in enumerate(DEMO_WORKOUTS):
        workout_id = db.execute(
            "INSERT INTO workouts(program_id, name, position) VALUES (?, ?, ?)",
            (program_id, name, position),
        ).lastrowid
        for exercise_position, (exercise_name, reps, weight) in enumerate(exercises):
            exercise_id = db.execute(
                "INSERT INTO exercises(workout_id, name, position) VALUES (?, ?, ?)",
                (workout_id, exercise_name, exercise_position),
            ).lastrowid
            db.executemany(
                "INSERT INTO exercise_sets(exercise_id, position, reps, weight_kg) "
                "VALUES (?, ?, ?, ?)",
                [(exercise_id, index, reps, weight) for index in range(3)],
            )
