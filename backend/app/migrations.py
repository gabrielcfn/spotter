DOMAIN_SCHEMA = (
    """CREATE TABLE programs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
        name TEXT NOT NULL CHECK(length(trim(name)) > 0),
        is_active INTEGER NOT NULL DEFAULT 0 CHECK(is_active IN (0, 1)),
        seeded_at TEXT
    ) STRICT""",
    "CREATE INDEX programs_user ON programs(user_id)",
    "CREATE UNIQUE INDEX programs_active ON programs(user_id) WHERE is_active = 1",
    """CREATE TABLE workouts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        program_id INTEGER NOT NULL REFERENCES programs(id) ON DELETE RESTRICT,
        name TEXT NOT NULL CHECK(length(trim(name)) > 0),
        position INTEGER NOT NULL CHECK(position >= 0),
        deleted_at TEXT
    ) STRICT""",
    "CREATE INDEX workouts_program ON workouts(program_id, deleted_at, position)",
    """CREATE TABLE exercises (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        workout_id INTEGER NOT NULL REFERENCES workouts(id) ON DELETE RESTRICT,
        name TEXT NOT NULL CHECK(length(trim(name)) > 0),
        position INTEGER NOT NULL CHECK(position >= 0)
    ) STRICT""",
    "CREATE INDEX exercises_workout ON exercises(workout_id, position)",
    """CREATE TABLE exercise_sets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exercise_id INTEGER NOT NULL REFERENCES exercises(id) ON DELETE CASCADE,
        position INTEGER NOT NULL CHECK(position >= 0),
        reps INTEGER NOT NULL CHECK(reps >= 1),
        weight_kg INTEGER NOT NULL CHECK(weight_kg >= 0)
    ) STRICT""",
    "CREATE INDEX sets_exercise ON exercise_sets(exercise_id, position)",
    """CREATE TABLE scheduled_workouts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
        source_workout_id INTEGER NOT NULL REFERENCES workouts(id) ON DELETE RESTRICT,
        date TEXT NOT NULL,
        position INTEGER NOT NULL CHECK(position >= 0),
        name TEXT NOT NULL CHECK(length(trim(name)) > 0),
        UNIQUE(user_id, date, source_workout_id)
    ) STRICT""",
    "CREATE INDEX scheduled_week ON scheduled_workouts(user_id, date, position)",
    "CREATE INDEX scheduled_source ON scheduled_workouts(source_workout_id, date)",
    """CREATE TABLE scheduled_exercises (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheduled_workout_id INTEGER NOT NULL
            REFERENCES scheduled_workouts(id) ON DELETE CASCADE,
        source_exercise_id INTEGER REFERENCES exercises(id) ON DELETE SET NULL,
        name TEXT NOT NULL CHECK(length(trim(name)) > 0),
        position INTEGER NOT NULL CHECK(position >= 0),
        UNIQUE(scheduled_workout_id, source_exercise_id)
    ) STRICT""",
    "CREATE INDEX scheduled_exercise_parent "
    "ON scheduled_exercises(scheduled_workout_id, position)",
    "CREATE INDEX scheduled_exercise_source ON scheduled_exercises(source_exercise_id)",
    """CREATE TABLE scheduled_sets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheduled_exercise_id INTEGER NOT NULL
            REFERENCES scheduled_exercises(id) ON DELETE CASCADE,
        source_set_id INTEGER REFERENCES exercise_sets(id) ON DELETE SET NULL,
        position INTEGER NOT NULL CHECK(position >= 0),
        reps INTEGER NOT NULL CHECK(reps >= 1),
        weight_kg INTEGER NOT NULL CHECK(weight_kg >= 0),
        UNIQUE(scheduled_exercise_id, source_set_id)
    ) STRICT""",
    "CREATE INDEX scheduled_set_parent "
    "ON scheduled_sets(scheduled_exercise_id, position)",
    "CREATE INDEX scheduled_set_source ON scheduled_sets(source_set_id)",
    """CREATE TABLE daily_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
        date TEXT NOT NULL,
        original_text TEXT NOT NULL DEFAULT '',
        later_text TEXT NOT NULL DEFAULT '',
        UNIQUE(user_id, date)
    ) STRICT""",
)
