import sqlite3
import string
from datetime import date, timedelta

from fastapi import HTTPException

from app.database import utc_now


def tables(scheduled: bool):
    if scheduled:
        return (
            "scheduled_workouts",
            "scheduled_exercises",
            "scheduled_sets",
            "scheduled_workout_id",
            "scheduled_exercise_id",
        )
    return "workouts", "exercises", "exercise_sets", "workout_id", "exercise_id"


class TrainingStore:
    def __init__(self, db: sqlite3.Connection, user_id: int, today: date):
        self.db = db
        self.user_id = user_id
        self.today = today.isoformat()

    def program_row(self):
        row = self.db.execute(
            "SELECT * FROM programs WHERE user_id = ? AND is_active = 1",
            (self.user_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(404, "Nenhum programa ativo.")
        return row

    def children(self, table, parent_column, parent_id):
        return self.db.execute(
            f"SELECT * FROM {table} WHERE {parent_column} = ? ORDER BY position, id",
            (parent_id,),
        ).fetchall()

    def normalize(self, table, rows, ids=None):
        ids = [row["id"] for row in rows] if ids is None else ids
        if len(ids) != len(rows) or set(ids) != {row["id"] for row in rows}:
            raise HTTPException(422, "Informe todos os IDs da lista, sem repetição.")
        self.db.executemany(
            f"UPDATE {table} SET position = ? WHERE id = ?",
            [(position, row_id) for position, row_id in enumerate(ids)],
        )

    def workouts(self, program_id):
        return self.db.execute(
            "SELECT * FROM workouts WHERE program_id = ? AND deleted_at IS NULL "
            "ORDER BY position, id",
            (program_id,),
        ).fetchall()

    def program(self):
        row = self.program_row()
        workouts = self.workouts(row["id"])
        used = {item["name"].strip().upper() for item in workouts}
        suggestion = next(
            (name for name in string.ascii_uppercase if name not in used), None
        )
        return {
            **dict(row),
            "next_workout_name": suggestion if len(workouts) < 26 else None,
            "workouts": [self.workout_data(item) for item in workouts],
        }

    def patch_program(self, changes):
        row = self.program_row()
        self.patch("programs", row, changes)
        return self.program()

    def workout(self, workout_id, scheduled=False):
        if scheduled:
            row = self.db.execute(
                "SELECT * FROM scheduled_workouts WHERE id = ? AND user_id = ?",
                (workout_id, self.user_id),
            ).fetchone()
        else:
            row = self.db.execute(
                "SELECT w.* FROM workouts w JOIN programs p ON p.id = w.program_id "
                "WHERE w.id = ? AND p.user_id = ? AND p.is_active = 1 "
                "AND w.deleted_at IS NULL",
                (workout_id, self.user_id),
            ).fetchone()
        if row is None:
            raise HTTPException(404, "Treino não encontrado.")
        return row

    def editable(self, workout, scheduled):
        if scheduled and workout["date"] < self.today:
            raise HTTPException(409, "Treinos de dias passados estão bloqueados.")

    def exercise(self, exercise_id, scheduled=False):
        _, table, _, parent, _ = tables(scheduled)
        row = self.db.execute(
            f"SELECT * FROM {table} WHERE id = ?", (exercise_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(404, "Exercício não encontrado.")
        self.workout(row[parent], scheduled)
        return row

    def exercise_set(self, set_id, scheduled=False):
        _, _, table, _, parent = tables(scheduled)
        row = self.db.execute(
            f"SELECT * FROM {table} WHERE id = ?", (set_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(404, "Série não encontrada.")
        self.exercise(row[parent], scheduled)
        return row

    def exercise_data(self, row, scheduled=False):
        _, _, sets, _, parent = tables(scheduled)
        return {
            **dict(row),
            "sets": [dict(item) for item in self.children(sets, parent, row["id"])],
        }

    def workout_data(self, row, scheduled=False):
        _, exercises, _, parent, _ = tables(scheduled)
        return {
            **dict(row),
            "exercises": [
                self.exercise_data(item, scheduled)
                for item in self.children(exercises, parent, row["id"])
            ],
        }

    def patch(self, table, row, changes):
        changed = {key: value for key, value in changes.items() if row[key] != value}
        if changed:
            assignments = ", ".join(f"{key} = ?" for key in changed)
            self.db.execute(
                f"UPDATE {table} SET {assignments} WHERE id = ?",
                (*changed.values(), row["id"]),
            )
        return changed

    def future_workouts(self, source_id):
        return self.db.execute(
            "SELECT * FROM scheduled_workouts WHERE source_workout_id = ? "
            "AND user_id = ? AND date > ? ORDER BY date, position, id",
            (source_id, self.user_id, self.today),
        ).fetchall()

    def future_exercises(self, source_id):
        return self.db.execute(
            "SELECT e.* FROM scheduled_exercises e "
            "JOIN scheduled_workouts w ON w.id = e.scheduled_workout_id "
            "WHERE e.source_exercise_id = ? AND w.user_id = ? AND w.date > ?",
            (source_id, self.user_id, self.today),
        ).fetchall()

    def future_sets(self, source_id):
        return self.db.execute(
            "SELECT s.* FROM scheduled_sets s "
            "JOIN scheduled_exercises e ON e.id = s.scheduled_exercise_id "
            "JOIN scheduled_workouts w ON w.id = e.scheduled_workout_id "
            "WHERE s.source_set_id = ? AND w.user_id = ? AND w.date > ?",
            (source_id, self.user_id, self.today),
        ).fetchall()

    def create_workout(self, name):
        program = self.program()
        if len(program["workouts"]) >= 26:
            raise HTTPException(409, "Limite de 26 treinos por programa.")
        row_id = self.db.execute(
            "INSERT INTO workouts(program_id, name, position) VALUES (?, ?, ?)",
            (
                program["id"],
                name or program["next_workout_name"],
                len(program["workouts"]),
            ),
        ).lastrowid
        return self.workout_data(self.workout(row_id))

    def patch_workout(self, workout_id, changes):
        row = self.workout(workout_id)
        changed = self.patch("workouts", row, changes)
        for future in self.future_workouts(workout_id):
            self.patch("scheduled_workouts", future, changed)
        return self.workout_data(self.workout(workout_id))

    def delete_workout(self, workout_id, confirmed):
        row = self.workout(workout_id)
        if not confirmed:
            raise HTTPException(
                409, "Confirme a exclusão e remoção dos treinos futuros."
            )
        dates = {item["date"] for item in self.future_workouts(workout_id)}
        self.db.execute(
            "DELETE FROM scheduled_workouts WHERE source_workout_id = ? "
            "AND user_id = ? AND date > ?",
            (workout_id, self.user_id, self.today),
        )
        self.db.execute(
            "UPDATE workouts SET deleted_at = ? WHERE id = ?", (utc_now(), workout_id)
        )
        self.normalize("workouts", self.workouts(row["program_id"]))
        for day in dates:
            self.normalize_day(day)

    def copy_set(self, row, parent_id, position):
        self.db.execute(
            "INSERT INTO scheduled_sets(scheduled_exercise_id, source_set_id, "
            "position, reps, weight_kg) VALUES (?, ?, ?, ?, ?)",
            (parent_id, row["id"], position, row["reps"], row["weight_kg"]),
        )

    def copy_exercise(self, row, parent_id, position):
        exercise_id = self.db.execute(
            "INSERT INTO scheduled_exercises(scheduled_workout_id, source_exercise_id, "
            "name, position) VALUES (?, ?, ?, ?)",
            (parent_id, row["id"], row["name"], position),
        ).lastrowid
        for index, item in enumerate(
            self.children("exercise_sets", "exercise_id", row["id"])
        ):
            self.copy_set(item, exercise_id, index)

    def create_exercise(self, workout_id, payload, scheduled=False):
        workout = self.workout(workout_id, scheduled)
        self.editable(workout, scheduled)
        _, table, sets, parent, set_parent = tables(scheduled)
        position = len(self.children(table, parent, workout_id))
        row_id = self.db.execute(
            f"INSERT INTO {table}({parent}, name, position) VALUES (?, ?, ?)",
            (workout_id, payload["name"], position),
        ).lastrowid
        self.db.executemany(
            f"INSERT INTO {sets}({set_parent}, position, reps, weight_kg) "
            "VALUES (?, ?, ?, ?)",
            [
                (row_id, index, item["reps"], item["weight_kg"])
                for index, item in enumerate(payload["sets"])
            ],
        )
        row = self.exercise(row_id, scheduled)
        if not scheduled:
            for future in self.future_workouts(workout_id):
                count = len(
                    self.children(
                        "scheduled_exercises", "scheduled_workout_id", future["id"]
                    )
                )
                self.copy_exercise(row, future["id"], count)
        return self.exercise_data(row, scheduled)

    def patch_exercise(self, exercise_id, changes, scheduled=False):
        row = self.exercise(exercise_id, scheduled)
        _, table, _, parent, _ = tables(scheduled)
        self.editable(self.workout(row[parent], scheduled), scheduled)
        changed = self.patch(table, row, changes)
        if not scheduled:
            for future in self.future_exercises(exercise_id):
                self.patch("scheduled_exercises", future, changed)
        return self.exercise_data(self.exercise(exercise_id, scheduled), scheduled)

    def delete_exercise(self, exercise_id, scheduled=False):
        row = self.exercise(exercise_id, scheduled)
        _, table, _, parent, _ = tables(scheduled)
        self.editable(self.workout(row[parent], scheduled), scheduled)
        future_parents = set()
        if not scheduled:
            for future in self.future_exercises(exercise_id):
                future_parents.add(future["scheduled_workout_id"])
                self.db.execute(
                    "DELETE FROM scheduled_exercises WHERE id = ?", (future["id"],)
                )
        self.db.execute(f"DELETE FROM {table} WHERE id = ?", (exercise_id,))
        self.normalize(table, self.children(table, parent, row[parent]))
        for parent_id in future_parents:
            self.normalize(
                "scheduled_exercises",
                self.children("scheduled_exercises", "scheduled_workout_id", parent_id),
            )

    def create_set(self, exercise_id, payload, scheduled=False):
        row = self.exercise(exercise_id, scheduled)
        _, _, table, workout_parent, parent = tables(scheduled)
        self.editable(self.workout(row[workout_parent], scheduled), scheduled)
        position = len(self.children(table, parent, exercise_id))
        row_id = self.db.execute(
            f"INSERT INTO {table}({parent}, position, reps, weight_kg) "
            "VALUES (?, ?, ?, ?)",
            (exercise_id, position, payload["reps"], payload["weight_kg"]),
        ).lastrowid
        item = self.exercise_set(row_id, scheduled)
        if not scheduled:
            for future in self.future_exercises(exercise_id):
                count = len(
                    self.children(
                        "scheduled_sets", "scheduled_exercise_id", future["id"]
                    )
                )
                self.copy_set(item, future["id"], count)
        return dict(item)

    def patch_set(self, set_id, changes, scheduled=False):
        row = self.exercise_set(set_id, scheduled)
        _, _, table, workout_parent, parent = tables(scheduled)
        exercise = self.exercise(row[parent], scheduled)
        self.editable(self.workout(exercise[workout_parent], scheduled), scheduled)
        changed = self.patch(table, row, changes)
        if not scheduled:
            for future in self.future_sets(set_id):
                self.patch("scheduled_sets", future, changed)
        return dict(self.exercise_set(set_id, scheduled))

    def delete_set(self, set_id, scheduled=False):
        row = self.exercise_set(set_id, scheduled)
        _, _, table, workout_parent, parent = tables(scheduled)
        exercise = self.exercise(row[parent], scheduled)
        self.editable(self.workout(exercise[workout_parent], scheduled), scheduled)
        future_parents = set()
        if not scheduled:
            for future in self.future_sets(set_id):
                future_parents.add(future["scheduled_exercise_id"])
                self.db.execute(
                    "DELETE FROM scheduled_sets WHERE id = ?", (future["id"],)
                )
        self.db.execute(f"DELETE FROM {table} WHERE id = ?", (set_id,))
        self.normalize(table, self.children(table, parent, row[parent]))
        for parent_id in future_parents:
            self.normalize(
                "scheduled_sets",
                self.children("scheduled_sets", "scheduled_exercise_id", parent_id),
            )

    def order_children(self, parent_id, ids, level, scheduled=False):
        _, exercises, sets, workout_parent, set_parent = tables(scheduled)
        if level == "exercises":
            workout = self.workout(parent_id, scheduled)
            table, parent, source = exercises, workout_parent, "source_exercise_id"
            futures = [] if scheduled else self.future_workouts(parent_id)
        else:
            exercise = self.exercise(parent_id, scheduled)
            workout = self.workout(exercise[workout_parent], scheduled)
            table, parent, source = sets, set_parent, "source_set_id"
            futures = [] if scheduled else self.future_exercises(parent_id)
        self.editable(workout, scheduled)
        rows = self.children(table, parent, parent_id)
        unchanged = ids == [row["id"] for row in rows]
        self.normalize(table, rows, ids)
        if not unchanged:
            rank = {row_id: index for index, row_id in enumerate(ids)}
            target = "scheduled_exercises" if level == "exercises" else "scheduled_sets"
            target_parent = (
                "scheduled_workout_id"
                if level == "exercises"
                else "scheduled_exercise_id"
            )
            for future in futures:
                copies = self.children(target, target_parent, future["id"])
                copies = sorted(
                    copies,
                    key=lambda item: (
                        item[source] not in rank,
                        rank.get(item[source], item["position"]),
                    ),
                )
                self.normalize(target, copies)

    def order_workouts(self, ids):
        self.normalize("workouts", self.workouts(self.program_row()["id"]), ids)

    def day_workouts(self, day):
        return self.db.execute(
            "SELECT * FROM scheduled_workouts WHERE user_id = ? AND date = ? "
            "ORDER BY position, id",
            (self.user_id, day),
        ).fetchall()

    def normalize_day(self, day, ids=None):
        self.normalize("scheduled_workouts", self.day_workouts(day), ids)

    def check_date(self, day):
        if day < self.today:
            raise HTTPException(409, "Não é permitido agendar ou mover para o passado.")

    def schedule(self, workout_id, day):
        self.check_date(day)
        row = self.workout(workout_id)
        row_id = self.db.execute(
            "INSERT INTO scheduled_workouts"
            "(user_id, source_workout_id, date, position, name) VALUES (?, ?, ?, ?, ?)",
            (self.user_id, workout_id, day, len(self.day_workouts(day)), row["name"]),
        ).lastrowid
        for index, item in enumerate(
            self.children("exercises", "workout_id", workout_id)
        ):
            self.copy_exercise(item, row_id, index)
        return self.workout_data(self.workout(row_id, True), True)

    def patch_schedule(self, workout_id, changes):
        row = self.workout(workout_id, True)
        self.editable(row, True)
        target = changes.get("date", row["date"])
        self.check_date(target)
        if target != row["date"]:
            self.workout(row["source_workout_id"])
        target_rows = [
            item for item in self.day_workouts(target) if item["id"] != workout_id
        ]
        position = changes.get(
            "position", len(target_rows) if target != row["date"] else row["position"]
        )
        if position > len(target_rows):
            raise HTTPException(422, "Posição fora dos limites do dia.")
        self.patch("scheduled_workouts", row, {**changes, "position": position})
        target_ids = [item["id"] for item in target_rows]
        target_ids.insert(position, workout_id)
        self.normalize_day(target, target_ids)
        if target != row["date"]:
            self.normalize_day(row["date"])
        return self.workout_data(self.workout(workout_id, True), True)

    def delete_schedule(self, workout_id):
        row = self.workout(workout_id, True)
        self.editable(row, True)
        self.db.execute("DELETE FROM scheduled_workouts WHERE id = ?", (workout_id,))
        self.normalize_day(row["date"])

    def order_day(self, day, ids):
        self.check_date(day)
        self.normalize_day(day, ids)

    def note(self, day):
        row = self.db.execute(
            "SELECT date, original_text, later_text FROM daily_notes "
            "WHERE user_id = ? AND date = ?",
            (self.user_id, day),
        ).fetchone()
        return (
            dict(row) if row else {"date": day, "original_text": "", "later_text": ""}
        )

    def patch_note(self, day, changes):
        allowed = "later_text" if day < self.today else "original_text"
        if set(changes) != {allowed}:
            raise HTTPException(
                409, "Este campo de anotação está bloqueado nesta data."
            )
        self.db.execute(
            f"INSERT INTO daily_notes(user_id, date, {allowed}) VALUES (?, ?, ?) "
            f"ON CONFLICT(user_id, date) DO UPDATE SET {allowed} = excluded.{allowed}",
            (self.user_id, day, changes[allowed]),
        )
        return self.note(day)

    def week(self, anchor):
        try:
            monday = anchor - timedelta(days=anchor.weekday())
            dates = [(monday + timedelta(days=index)).isoformat() for index in range(7)]
        except OverflowError as error:
            raise HTTPException(422, "Semana fora do intervalo de datas.") from error
        return {
            "start": dates[0],
            "end": dates[-1],
            "today": self.today,
            "days": [
                {
                    "date": day,
                    "workouts": [
                        self.workout_data(row, True) for row in self.day_workouts(day)
                    ],
                    "note": self.note(day),
                }
                for day in dates
            ],
        }
