import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Mount

from app import training_api
from app.auth import token_hash
from app.database import connect, initialize_database
from app.main import create_app
from app.training_store import TrainingStore


@pytest.fixture
def clock(monkeypatch):
    value = [datetime(2026, 12, 10, 12, tzinfo=UTC)]
    monkeypatch.setattr(training_api, "now_utc", lambda: value[0])
    return value


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "spotter.sqlite3"


@pytest.fixture
def client(db_path, clock):
    with TestClient(create_app(database_path=db_path)) as client:
        client.headers["X-Timezone"] = "UTC"
        assert (
            client.post(
                "/api/login", json={"username": "user", "password": "password"}
            ).status_code
            == 200
        )
        yield client


def program(client):
    response = client.get("/api/program")
    assert response.status_code == 200, response.text
    return response.json()


def schedule(client, workout_id=1, day="2026-12-10"):
    response = client.post(
        "/api/scheduled-workouts", json={"workout_id": workout_id, "date": day}
    )
    assert response.status_code == 201, response.text
    return response.json()


def occurrence(client, row_id):
    response = client.get(f"/api/scheduled-workouts/{row_id}")
    assert response.status_code == 200, response.text
    return response.json()


def test_seed_reopens_without_resetting_edits_or_deleted_workouts(client, db_path):
    data = program(client)
    assert [w["name"] for w in data["workouts"]] == list("ABCD")
    assert len(data["workouts"][0]["exercises"]) == 3
    assert data["workouts"][3]["exercises"][2]["sets"][0]["weight_kg"] == 0
    assert (
        client.patch("/api/program", json={"name": "Meu programa"}).status_code == 200
    )
    assert client.delete("/api/workouts/3?confirm=true").status_code == 204
    initialize_database(db_path)
    assert program(client)["name"] == "Meu programa"
    assert [w["name"] for w in program(client)["workouts"]] == ["A", "B", "D"]
    with connect(db_path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 2
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_first_free_letter_renames_and_independent_identity(client):
    assert client.delete("/api/workouts/3?confirm=true").status_code == 204
    assert program(client)["next_workout_name"] == "C"
    replacement = client.post("/api/workouts", json={}).json()
    assert replacement["name"] == "C" and replacement["id"] > 4
    assert client.patch("/api/workouts/1", json={"name": " Peito "}).status_code == 200
    assert program(client)["next_workout_name"] == "A"
    assert client.post("/api/workouts", json={}).json()["name"] == "A"
    assert client.post("/api/workouts", json={"name": "Peito"}).status_code == 201


def test_limit_26_is_atomic_under_concurrent_creation(client, db_path):
    with connect(db_path) as db:
        db.executemany(
            "INSERT INTO workouts(program_id, name, position) VALUES (1, ?, ?)",
            [(chr(65 + index), index) for index in range(4, 25)],
        )
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(
            pool.map(lambda _: client.post("/api/workouts", json={}), range(2))
        )
    assert sorted(response.status_code for response in results) == [201, 409]
    assert len(program(client)["workouts"]) == 26
    assert program(client)["next_workout_name"] is None
    assert client.delete("/api/workouts/1?confirm=true").status_code == 204
    assert client.post("/api/workouts", json={}).json()["name"] == "A"


def test_connection_can_follow_a_request_between_worker_threads(client, db_path):
    with connect(db_path) as db, ThreadPoolExecutor(max_workers=1) as pool:
        count = pool.submit(
            lambda: db.execute("SELECT count(*) FROM programs").fetchone()[0]
        ).result()
    assert count == 1


def test_schedule_copies_moves_without_copying_and_rejects_duplicates(client):
    a = schedule(client)
    b = schedule(client, 2)
    assert a["source_workout_id"] == 1
    assert a["exercises"][0]["source_exercise_id"] == 1
    assert (
        client.post(
            "/api/scheduled-workouts", json={"workout_id": 1, "date": "2026-12-10"}
        ).status_code
        == 409
    )
    assert (
        client.put(
            "/api/days/2026-12-10/workout-order", json={"ids": [b["id"], a["id"]]}
        ).status_code
        == 200
    )
    moved = client.patch(
        f"/api/scheduled-workouts/{a['id']}", json={"date": "2026-12-14", "position": 0}
    )
    assert moved.status_code == 200
    assert moved.json()["id"] == a["id"]
    assert moved.json()["exercises"] == a["exercises"]
    assert occurrence(client, b["id"])["position"] == 0
    schedule(client, 1, "2026-12-15")
    assert (
        client.patch(
            f"/api/scheduled-workouts/{a['id']}",
            json={"date": "2026-12-15", "name": "Não deve mudar"},
        ).status_code
        == 409
    )
    unchanged = occurrence(client, a["id"])
    assert unchanged["date"] == "2026-12-14" and unchanged["name"] == "A"


def test_real_daily_sets_and_exercises_never_mutate_template(client):
    item = schedule(client)
    added = client.post(
        f"/api/scheduled-workouts/{item['id']}/exercises",
        json={
            "name": "Local",
            "sets": [
                {"reps": 12, "weight_kg": 0},
                {"reps": 8, "weight_kg": 5},
            ],
        },
    )
    assert added.status_code == 201
    ex = added.json()
    assert ex["source_exercise_id"] is None
    assert [s["reps"] for s in ex["sets"]] == [12, 8]
    row = client.post(
        f"/api/scheduled-exercises/{ex['id']}/sets", json={"reps": 6, "weight_kg": 8}
    ).json()
    assert row["source_set_id"] is None
    assert (
        client.patch(
            f"/api/scheduled-sets/{row['id']}", json={"reps": 7, "weight_kg": 9}
        ).json()["weight_kg"]
        == 9
    )
    assert (
        client.patch(
            f"/api/scheduled-exercises/{ex['id']}", json={"name": "Local editado"}
        ).status_code
        == 200
    )
    assert (
        client.delete(f"/api/scheduled-sets/{ex['sets'][0]['id']}").status_code == 204
    )
    assert len(program(client)["workouts"][0]["exercises"]) == 3
    assert client.delete(f"/api/scheduled-exercises/{ex['id']}").status_code == 204
    assert len(occurrence(client, item["id"])["exercises"]) == 3


def test_field_precedence_updates_only_tomorrow_and_untouched_fields_survive(
    client, clock
):
    past = schedule(client)
    clock[0] = datetime(2026, 12, 11, 12, tzinfo=UTC)
    today = schedule(client, day="2026-12-11")
    future = schedule(client, day="2026-12-12")
    future_set = future["exercises"][0]["sets"][0]["id"]
    model_set = program(client)["workouts"][0]["exercises"][0]["sets"][0]["id"]
    assert (
        client.patch(
            f"/api/scheduled-sets/{future_set}", json={"weight_kg": 35}
        ).status_code
        == 200
    )
    assert client.patch(f"/api/sets/{model_set}", json={"reps": 12}).status_code == 200
    values = occurrence(client, future["id"])["exercises"][0]["sets"][0]
    assert (values["reps"], values["weight_kg"]) == (12, 35)
    for item in (past, today):
        value = occurrence(client, item["id"])["exercises"][0]["sets"][0]
        assert (value["reps"], value["weight_kg"]) == (10, 20)
    client.patch(f"/api/sets/{model_set}", json={"weight_kg": 40})
    assert (
        occurrence(client, future["id"])["exercises"][0]["sets"][0]["weight_kg"] == 40
    )
    client.patch(f"/api/scheduled-sets/{future_set}", json={"weight_kg": 45})
    client.patch(f"/api/sets/{model_set}", json={"weight_kg": 40})
    assert (
        occurrence(client, future["id"])["exercises"][0]["sets"][0]["weight_kg"] == 45
    )
    client.patch("/api/workouts/1", json={"name": "Peito"})
    client.patch("/api/exercises/1", json={"name": "Supino editado"})
    assert occurrence(client, today["id"])["name"] == "A"
    assert occurrence(client, future["id"])["name"] == "Peito"
    assert occurrence(client, future["id"])["exercises"][0]["name"] == "Supino editado"


def test_structural_additions_and_removals_preserve_today_and_history(client, clock):
    past = schedule(client)
    clock[0] = datetime(2026, 12, 11, 12, tzinfo=UTC)
    today = schedule(client, day="2026-12-11")
    future = schedule(client, day="2026-12-12")
    extra = client.post(
        "/api/workouts/1/exercises",
        json={"name": "Novo", "sets": [{"reps": 9, "weight_kg": 0}]},
    ).json()
    assert len(occurrence(client, future["id"])["exercises"]) == 4
    assert len(occurrence(client, today["id"])["exercises"]) == 3
    new_set = client.post(
        "/api/exercises/1/sets", json={"reps": 8, "weight_kg": 30}
    ).json()
    assert len(occurrence(client, future["id"])["exercises"][0]["sets"]) == 4
    assert client.delete(f"/api/sets/{new_set['id']}").status_code == 204
    first = future["exercises"][0]["sets"][0]
    client.patch(f"/api/scheduled-sets/{first['id']}", json={"weight_kg": 99})
    assert client.delete("/api/sets/1").status_code == 204
    remaining = occurrence(client, future["id"])["exercises"][0]["sets"]
    assert len(remaining) == 2 and all(s["source_set_id"] != 1 for s in remaining)
    for item in (past, today):
        preserved = occurrence(client, item["id"])["exercises"][0]["sets"][0]
        assert preserved["weight_kg"] == 20 and preserved["source_set_id"] is None
    assert client.delete("/api/exercises/1").status_code == 204
    assert len(occurrence(client, future["id"])["exercises"]) == 3
    for item in (past, today):
        preserved = occurrence(client, item["id"])["exercises"][0]
        assert preserved["name"] == "Supino reto"
        assert preserved["source_exercise_id"] is None and len(preserved["sets"]) == 3
    assert client.delete(f"/api/exercises/{extra['id']}").status_code == 204


def test_deleted_individual_copy_is_not_recreated_by_template_edits(client):
    item = schedule(client, day="2026-12-11")
    ex = item["exercises"][0]
    assert client.delete(f"/api/scheduled-exercises/{ex['id']}").status_code == 204
    client.patch("/api/exercises/1", json={"name": "Renomeado"})
    client.post("/api/exercises/1/sets", json={"reps": 5, "weight_kg": 0})
    assert len(occurrence(client, item["id"])["exercises"]) == 2


def test_model_order_preserves_locals_at_end_and_does_not_touch_today(client):
    today = schedule(client)
    future = schedule(client, day="2026-12-11")
    local = client.post(
        f"/api/scheduled-workouts/{future['id']}/exercises",
        json={"name": "Local"},
    ).json()
    ids = [ex["id"] for ex in program(client)["workouts"][0]["exercises"]]
    assert (
        client.put(
            "/api/workouts/1/exercise-order", json={"ids": ids[::-1]}
        ).status_code
        == 200
    )
    result = occurrence(client, future["id"])["exercises"]
    assert [ex["source_exercise_id"] for ex in result] == ids[::-1] + [None]
    assert result[-1]["id"] == local["id"]
    assert [
        ex["source_exercise_id"] for ex in occurrence(client, today["id"])["exercises"]
    ] == ids
    sets = program(client)["workouts"][0]["exercises"][-1]["sets"]
    copied_exercise = result[-2]
    assert copied_exercise["source_exercise_id"] == 1
    local_set = client.post(
        f"/api/scheduled-exercises/{copied_exercise['id']}/sets",
        json={"reps": 7, "weight_kg": 0},
    ).json()
    assert (
        client.put(
            "/api/exercises/1/set-order", json={"ids": [s["id"] for s in sets][::-1]}
        ).status_code
        == 200
    )
    reordered = occurrence(client, future["id"])["exercises"][-2]["sets"]
    expected_sources = [s["id"] for s in reversed(sets)] + [None]
    assert [s["source_set_id"] for s in reordered] == expected_sources
    assert reordered[-1]["id"] == local_set["id"]
    assert (
        client.put("/api/program/workout-order", json={"ids": [4, 3, 2, 1]}).status_code
        == 200
    )
    assert [w["id"] for w in program(client)["workouts"]] == [4, 3, 2, 1]
    assert (
        client.put("/api/program/workout-order", json={"ids": [1, 1, 2, 3]}).status_code
        == 422
    )
    assert [w["id"] for w in program(client)["workouts"]] == [4, 3, 2, 1]


def test_confirmed_workout_deletion_preserves_today_and_history(client, clock):
    past = schedule(client)
    clock[0] = datetime(2026, 12, 11, 12, tzinfo=UTC)
    today = schedule(client, day="2026-12-11")
    future = schedule(client, day="2026-12-12")
    other = schedule(client, 2, "2026-12-12")
    assert client.delete("/api/workouts/1").status_code == 409
    assert client.delete("/api/workouts/1?confirm=false").status_code == 409
    assert occurrence(client, future["id"])["name"] == "A"
    assert client.delete("/api/workouts/1?confirm=true").status_code == 204
    assert client.get(f"/api/scheduled-workouts/{future['id']}").status_code == 404
    assert occurrence(client, other["id"])["position"] == 0
    assert occurrence(client, past["id"])["name"] == "A"
    assert occurrence(client, today["id"])["name"] == "A"
    row_id = today["exercises"][0]["sets"][0]["id"]
    assert (
        client.patch(
            f"/api/scheduled-sets/{row_id}", json={"weight_kg": 22}
        ).status_code
        == 200
    )
    assert client.get("/api/workouts/1").status_code == 404


@pytest.mark.parametrize(
    "operation",
    [
        ("patch", "/api/scheduled-workouts/{w}", {"name": "Alterado"}),
        ("patch", "/api/scheduled-workouts/{w}", {"date": "2026-12-12"}),
        ("delete", "/api/scheduled-workouts/{w}", None),
        ("post", "/api/scheduled-workouts/{w}/exercises", {"name": "Novo"}),
        ("patch", "/api/scheduled-exercises/{e}", {"name": "Novo"}),
        ("delete", "/api/scheduled-exercises/{e}", None),
        ("post", "/api/scheduled-exercises/{e}/sets", {"reps": 10, "weight_kg": 0}),
        ("patch", "/api/scheduled-sets/{s}", {"reps": 8}),
        ("delete", "/api/scheduled-sets/{s}", None),
        ("put", "/api/days/2026-12-10/workout-order", None),
        ("put", "/api/scheduled-workouts/{w}/exercise-order", {"ids": []}),
        ("put", "/api/scheduled-exercises/{e}/set-order", {"ids": []}),
    ],
)
def test_past_operations_are_blocked(client, clock, operation):
    item = schedule(client)
    clock[0] = datetime(2026, 12, 11, 12, tzinfo=UTC)
    method, path, payload = operation
    path = path.format(
        w=item["id"],
        e=item["exercises"][0]["id"],
        s=item["exercises"][0]["sets"][0]["id"],
    )
    if path.startswith("/api/days/"):
        payload = {"ids": [item["id"]]}
    response = client.request(method, path, **({"json": payload} if payload else {}))
    assert response.status_code == 409, response.text
    assert occurrence(client, item["id"]) == item


def test_past_destinations_and_invalid_positions_are_blocked(client):
    assert (
        client.post(
            "/api/scheduled-workouts", json={"workout_id": 1, "date": "2026-12-09"}
        ).status_code
        == 409
    )
    item = schedule(client)
    assert (
        client.patch(
            f"/api/scheduled-workouts/{item['id']}", json={"date": "2026-12-09"}
        ).status_code
        == 409
    )
    assert (
        client.patch(
            f"/api/scheduled-workouts/{item['id']}",
            json={"position": 10, "name": "Não"},
        ).status_code
        == 422
    )
    assert occurrence(client, item["id"]) == item


def test_daily_notes_block_original_and_separate_later_text(client, clock):
    path = "/api/notes/2026-12-10"
    assert client.patch(path, json={"original_text": "Original"}).status_code == 200
    assert client.patch(path, json={"later_text": "Não"}).status_code == 409
    clock[0] = datetime(2026, 12, 11, 12, tzinfo=UTC)
    assert client.patch(path, json={"original_text": ""}).status_code == 409
    assert (
        client.patch(
            path, json={"original_text": "Não", "later_text": "Não"}
        ).status_code
        == 409
    )
    assert client.patch(path, json={"later_text": "Posterior"}).json() == {
        "date": "2026-12-10",
        "original_text": "Original",
        "later_text": "Posterior",
    }
    assert (
        client.patch(path, json={"later_text": ""}).json()["original_text"]
        == "Original"
    )
    assert (
        client.patch("/api/notes/2026-12-09", json={"later_text": "Sem treino"}).json()[
            "original_text"
        ]
        == ""
    )
    week = client.get("/api/week?date=2026-12-13").json()
    assert week["start"] == "2026-12-07" and week["end"] == "2026-12-13"
    assert len(week["days"]) == 7
    assert week["days"][3]["note"]["original_text"] == "Original"
    assert week["days"][3]["workouts"] == []


@pytest.mark.parametrize(
    "payload",
    [
        {"reps": 0, "weight_kg": 0},
        {"reps": True, "weight_kg": 0},
        {"reps": 10.5, "weight_kg": 1},
        {"reps": 10, "weight_kg": -1},
        {"reps": 10, "weight_kg": 2.5},
        {"reps": 10, "weight_kg": False},
        {"reps": "10", "weight_kg": 1},
        {"reps": 2**64, "weight_kg": 0},
        {"reps": 10, "weight_kg": 2**64},
    ],
)
def test_invalid_sets_are_rejected(client, payload):
    assert client.post("/api/exercises/1/sets", json=payload).status_code == 422


@pytest.mark.parametrize(
    "method,path,payload",
    [
        ("get", f"/api/workouts/{2**64}", None),
        ("patch", f"/api/sets/{2**64}", {"reps": 8}),
        (
            "post",
            "/api/scheduled-workouts",
            {"workout_id": 2**64, "date": "2026-12-10"},
        ),
    ],
)
def test_ids_must_fit_sqlite_integer_storage(client, method, path, payload):
    response = client.request(method, path, **({"json": payload} if payload else {}))
    assert response.status_code == 422


@pytest.mark.parametrize("payload", [{}, {"name": None}, {"name": " "}, {"user_id": 2}])
def test_invalid_patches_do_not_reset_fields(client, payload):
    assert client.patch("/api/workouts/1", json=payload).status_code == 422
    assert program(client)["workouts"][0]["name"] == "A"


@pytest.mark.parametrize(
    "day", ["2026-02-30", "2026-1-01", "1700000000", "2026-12-10T00:00:00"]
)
def test_invalid_dates(client, day):
    assert client.get("/api/week", params={"date": day}).status_code == 422
    assert (
        client.post(
            "/api/scheduled-workouts", json={"workout_id": 1, "date": day}
        ).status_code
        == 422
    )


def test_timezone_uses_server_clock_and_rejects_invalid_or_missing_header(
    client, clock
):
    clock[0] = datetime(2026, 12, 11, 1, tzinfo=UTC)
    assert (
        client.get("/api/week", headers={"X-Timezone": "America/Los_Angeles"}).json()[
            "today"
        ]
        == "2026-12-10"
    )
    assert (
        client.get("/api/week", headers={"X-Timezone": "Pacific/Auckland"}).json()[
            "today"
        ]
        == "2026-12-11"
    )
    assert client.get("/api/week", headers={"X-Timezone": "invalid"}).status_code == 422
    del client.headers["X-Timezone"]
    assert client.get("/api/week").status_code == 422


def test_all_writes_roll_back_on_failure(client, db_path, monkeypatch):
    def fail(*args):
        raise RuntimeError("Falha simulada durante cópia")

    monkeypatch.setattr(TrainingStore, "copy_exercise", fail)
    with pytest.raises(RuntimeError, match="Falha simulada"):
        client.post(
            "/api/scheduled-workouts", json={"workout_id": 1, "date": "2026-12-10"}
        )
    with connect(db_path) as db:
        assert db.execute("SELECT count(*) FROM scheduled_workouts").fetchone()[0] == 0


@pytest.fixture
def other(client, db_path):
    with connect(db_path) as db:
        db.execute("BEGIN IMMEDIATE")
        user_id = db.execute(
            "INSERT INTO users(username, created_at) VALUES ('other', '2026-12-10')"
        ).lastrowid
        db.execute(
            "INSERT INTO programs(user_id, name, is_active) VALUES (?, 'Outro', 1)",
            (user_id,),
        )
        store = TrainingStore(db, user_id, date(2026, 12, 10))
        workout = store.create_workout("A")
        exercise = store.create_exercise(
            workout["id"], {"name": "Privado", "sets": [{"reps": 10, "weight_kg": 5}]}
        )
        item = store.schedule(workout["id"], "2026-12-10")
        store.patch_note("2026-12-10", {"original_text": "Privada"})
        db.execute(
            "INSERT INTO sessions(user_id, token_hash, expires_at) VALUES (?, ?, ?)",
            (user_id, token_hash("other-token"), "2100-01-01T00:00:00+00:00"),
        )
    return {"workout": workout, "exercise": exercise, "occurrence": item}


@pytest.mark.parametrize(
    "method,path,payload",
    [
        ("get", "/api/workouts/{w}", None),
        ("patch", "/api/workouts/{w}", {"name": "Não"}),
        ("delete", "/api/workouts/{w}?confirm=true", None),
        ("patch", "/api/exercises/{e}", {"name": "Não"}),
        ("delete", "/api/exercises/{e}", None),
        ("patch", "/api/sets/{s}", {"reps": 1}),
        ("delete", "/api/sets/{s}", None),
        ("get", "/api/scheduled-workouts/{sw}", None),
        ("patch", "/api/scheduled-workouts/{sw}", {"name": "Não"}),
        ("delete", "/api/scheduled-workouts/{sw}", None),
        ("patch", "/api/scheduled-exercises/{se}", {"name": "Não"}),
        ("patch", "/api/scheduled-sets/{ss}", {"weight_kg": 1}),
    ],
)
def test_nested_resources_are_isolated_by_user(client, other, method, path, payload):
    item = other["occurrence"]
    path = path.format(
        w=other["workout"]["id"],
        e=other["exercise"]["id"],
        s=other["exercise"]["sets"][0]["id"],
        sw=item["id"],
        se=item["exercises"][0]["id"],
        ss=item["exercises"][0]["sets"][0]["id"],
    )
    response = client.request(method, path, **({"json": payload} if payload else {}))
    assert response.status_code == 404
    assert client.get("/api/notes/2026-12-10").json()["original_text"] == ""
    assert client.get("/api/week").json()["days"][3]["workouts"] == []
    own = client.get(
        f"/api/scheduled-workouts/{item['id']}",
        headers={"Cookie": "spotter_session=other-token"},
    )
    assert own.status_code == 200 and own.json() == item


def test_no_private_domain_route_can_bypass_authentication(client):
    client.cookies.clear()
    api = next(
        route.app
        for route in client.app.routes
        if isinstance(route, Mount) and route.path == "/api"
    )
    for route in api.routes:
        if "training" not in getattr(route, "tags", []):
            continue
        path = route.path.replace("{day}", "2026-12-10")
        for placeholder in ("workout_id", "exercise_id", "set_id"):
            path = path.replace("{" + placeholder + "}", "1")
        method = next(iter(route.methods))
        response = client.request(method, "/api" + path, json={})
        assert response.status_code == 401, (method, path, response.text)


def test_domain_mutations_reject_cross_origin_requests(client):
    assert (
        client.post(
            "/api/workouts", json={}, headers={"Origin": "http://other.example"}
        ).status_code
        == 403
    )
    assert (
        client.patch(
            "/api/notes/2026-12-10",
            json={"original_text": "Não"},
            headers={"Sec-Fetch-Site": "cross-site"},
        ).status_code
        == 403
    )
    assert len(program(client)["workouts"]) == 4


def test_multiple_programs_only_one_active_and_inactive_workouts_cannot_be_scheduled(
    client, db_path
):
    original = schedule(client)
    with connect(db_path) as db:
        second = db.execute(
            "INSERT INTO programs(user_id, name) VALUES (1, 'Segundo')"
        ).lastrowid
        new_workout = db.execute(
            "INSERT INTO workouts(program_id, name, position) VALUES (?, 'A', 0)",
            (second,),
        ).lastrowid
    assert (
        client.post(
            "/api/scheduled-workouts",
            json={"workout_id": new_workout, "date": "2026-12-10"},
        ).status_code
        == 404
    )
    with pytest.raises(sqlite3.IntegrityError), connect(db_path) as db:
        db.execute("UPDATE programs SET is_active = 1 WHERE id = ?", (second,))
    with connect(db_path) as db:
        db.execute("UPDATE programs SET is_active = 0 WHERE id = 1")
        db.execute("UPDATE programs SET is_active = 1 WHERE id = ?", (second,))
    schedule(client, new_workout)
    day = client.get("/api/week").json()["days"][3]
    assert len(day["workouts"]) == 2
    assert {w["source_workout_id"] for w in day["workouts"]} == {1, new_workout}
    set_id = original["exercises"][0]["sets"][0]["id"]
    assert (
        client.patch(
            f"/api/scheduled-sets/{set_id}", json={"weight_kg": 25}
        ).status_code
        == 200
    )
    assert (
        client.patch(
            f"/api/scheduled-workouts/{original['id']}", json={"date": "2026-12-11"}
        ).status_code
        == 404
    )
    initialize_database(db_path)
    assert program(client)["id"] == second


def test_seed_does_not_reactivate_existing_program_or_refill_empty_program(
    client, db_path
):
    for row in program(client)["workouts"]:
        assert (
            client.delete(f"/api/workouts/{row['id']}?confirm=true").status_code == 204
        )
    initialize_database(db_path)
    assert program(client)["workouts"] == []
    with connect(db_path) as db:
        db.execute("UPDATE programs SET is_active = 0")
    initialize_database(db_path)
    assert client.get("/api/program").status_code == 404
    with connect(db_path) as db:
        assert db.execute("SELECT count(*) FROM programs").fetchone()[0] == 1


def test_daily_reorders_are_local_and_deleted_sets_stay_deleted(client):
    item = schedule(client, day="2026-12-11")
    ex_ids = [e["id"] for e in item["exercises"]]
    assert (
        client.put(
            f"/api/scheduled-workouts/{item['id']}/exercise-order",
            json={"ids": ex_ids[::-1]},
        ).status_code
        == 200
    )
    assert [e["id"] for e in occurrence(client, item["id"])["exercises"]] == ex_ids[
        ::-1
    ]
    first = item["exercises"][0]
    set_ids = [s["id"] for s in first["sets"]]
    assert (
        client.put(
            f"/api/scheduled-exercises/{first['id']}/set-order",
            json={"ids": set_ids[::-1]},
        ).status_code
        == 200
    )
    assert client.delete(f"/api/scheduled-sets/{set_ids[1]}").status_code == 204
    client.patch("/api/sets/2", json={"reps": 99})
    preserved = occurrence(client, item["id"])["exercises"][-1]
    assert [s["id"] for s in preserved["sets"]] == [set_ids[2], set_ids[0]]
    assert [s["position"] for s in preserved["sets"]] == [0, 1]
    assert [e["id"] for e in program(client)["workouts"][0]["exercises"]] == [1, 2, 3]


def test_empty_workouts_and_exercises_are_valid_editing_states(client):
    workout = client.post("/api/workouts", json={}).json()
    assert workout["exercises"] == []
    exercise = client.post(
        f"/api/workouts/{workout['id']}/exercises", json={"name": "Novo"}
    ).json()
    assert exercise["sets"] == []
    item = schedule(client, workout["id"])
    assert item["exercises"][0]["sets"] == []


def test_daily_values_and_notes_survive_reopening_the_application(client, db_path):
    item = schedule(client)
    set_id = item["exercises"][0]["sets"][0]["id"]
    client.patch(f"/api/scheduled-sets/{set_id}", json={"weight_kg": 22, "reps": 8})
    client.patch("/api/notes/2026-12-10", json={"original_text": "Persistiu"})
    token = client.cookies["spotter_session"]
    with TestClient(create_app(database_path=db_path)) as reopened:
        response = reopened.get(
            "/api/week?date=2026-12-10",
            headers={"Cookie": f"spotter_session={token}", "X-Timezone": "UTC"},
        )
        assert response.status_code == 200
        day = response.json()["days"][3]
        assert day["note"]["original_text"] == "Persistiu"
        row = day["workouts"][0]["exercises"][0]["sets"][0]
        assert (row["reps"], row["weight_kg"]) == (8, 22)
