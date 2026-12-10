from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    Path,
    Query,
    Request,
    Response,
)

from app.auth import User, current_user, require_same_origin
from app.database import connect
from app.training_models import (
    MAX_INTEGER,
    CalendarDate,
    ExerciseCreate,
    NamePatch,
    NotePatch,
    Order,
    ScheduleCreate,
    SchedulePatch,
    SetCreate,
    SetPatch,
    WorkoutCreate,
)
from app.training_store import TrainingStore


def now_utc() -> datetime:
    return datetime.now(UTC)


def local_today(timezone: Annotated[str, Header(alias="X-Timezone")]) -> date:
    try:
        zone = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise HTTPException(
            422, "Informe um fuso IANA válido em X-Timezone."
        ) from error
    return now_utc().astimezone(zone).date()


def validate_origin(request: Request):
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        require_same_origin(request)


router = APIRouter(
    tags=["training"],
    dependencies=[Depends(current_user), Depends(validate_origin)],
)


def get_store(
    request: Request,
    user: Annotated[User, Depends(current_user)],
    today: Annotated[date, Depends(local_today)],
) -> Iterator[TrainingStore]:
    with connect(request.app.state.database_path) as db:
        db.execute("BEGIN" if request.method == "GET" else "BEGIN IMMEDIATE")
        yield TrainingStore(db, user.id, today)


Store = Annotated[TrainingStore, Depends(get_store, scope="function")]
RecordId = Annotated[int, Path(ge=1, le=MAX_INTEGER)]


@router.get("/program")
def program(store: Store):
    return store.program()


@router.patch("/program")
def patch_program(payload: NamePatch, store: Store):
    return store.patch_program(payload.model_dump(exclude_unset=True))


@router.put("/program/workout-order")
def order_workouts(payload: Order, store: Store):
    store.order_workouts(payload.ids)
    return payload


@router.post("/workouts", status_code=201)
def create_workout(payload: WorkoutCreate, store: Store):
    return store.create_workout(payload.name)


@router.get("/workouts/{workout_id}")
def workout(workout_id: RecordId, store: Store):
    return store.workout_data(store.workout(workout_id))


@router.patch("/workouts/{workout_id}")
def patch_workout(workout_id: RecordId, payload: NamePatch, store: Store):
    return store.patch_workout(workout_id, payload.model_dump(exclude_unset=True))


@router.delete("/workouts/{workout_id}", status_code=204)
def delete_workout(workout_id: RecordId, store: Store, confirm: bool = False):
    store.delete_workout(workout_id, confirm)
    return Response(status_code=204)


@router.post("/workouts/{workout_id}/exercises", status_code=201)
def create_exercise(workout_id: RecordId, payload: ExerciseCreate, store: Store):
    return store.create_exercise(workout_id, payload.model_dump())


@router.put("/workouts/{workout_id}/exercise-order")
def order_exercises(workout_id: RecordId, payload: Order, store: Store):
    store.order_children(workout_id, payload.ids, "exercises")
    return payload


@router.patch("/exercises/{exercise_id}")
def patch_exercise(exercise_id: RecordId, payload: NamePatch, store: Store):
    return store.patch_exercise(exercise_id, payload.model_dump(exclude_unset=True))


@router.delete("/exercises/{exercise_id}", status_code=204)
def delete_exercise(exercise_id: RecordId, store: Store):
    store.delete_exercise(exercise_id)
    return Response(status_code=204)


@router.post("/exercises/{exercise_id}/sets", status_code=201)
def create_set(exercise_id: RecordId, payload: SetCreate, store: Store):
    return store.create_set(exercise_id, payload.model_dump())


@router.put("/exercises/{exercise_id}/set-order")
def order_sets(exercise_id: RecordId, payload: Order, store: Store):
    store.order_children(exercise_id, payload.ids, "sets")
    return payload


@router.patch("/sets/{set_id}")
def patch_set(set_id: RecordId, payload: SetPatch, store: Store):
    return store.patch_set(set_id, payload.model_dump(exclude_unset=True))


@router.delete("/sets/{set_id}", status_code=204)
def delete_set(set_id: RecordId, store: Store):
    store.delete_set(set_id)
    return Response(status_code=204)


@router.get("/week")
def week(store: Store, on: Annotated[CalendarDate | None, Query(alias="date")] = None):
    return store.week(on or date.fromisoformat(store.today))


@router.post("/scheduled-workouts", status_code=201)
def schedule(payload: ScheduleCreate, store: Store):
    return store.schedule(payload.workout_id, payload.date.isoformat())


@router.get("/scheduled-workouts/{workout_id}")
def scheduled_workout(workout_id: RecordId, store: Store):
    return store.workout_data(store.workout(workout_id, True), True)


@router.patch("/scheduled-workouts/{workout_id}")
def patch_schedule(workout_id: RecordId, payload: SchedulePatch, store: Store):
    return store.patch_schedule(
        workout_id, payload.model_dump(mode="json", exclude_unset=True)
    )


@router.delete("/scheduled-workouts/{workout_id}", status_code=204)
def delete_schedule(workout_id: RecordId, store: Store):
    store.delete_schedule(workout_id)
    return Response(status_code=204)


@router.put("/days/{day}/workout-order")
def order_day(day: CalendarDate, payload: Order, store: Store):
    store.order_day(day.isoformat(), payload.ids)
    return payload


@router.post("/scheduled-workouts/{workout_id}/exercises", status_code=201)
def add_daily_exercise(workout_id: RecordId, payload: ExerciseCreate, store: Store):
    return store.create_exercise(workout_id, payload.model_dump(), True)


@router.put("/scheduled-workouts/{workout_id}/exercise-order")
def order_daily_exercises(workout_id: RecordId, payload: Order, store: Store):
    store.order_children(workout_id, payload.ids, "exercises", True)
    return payload


@router.patch("/scheduled-exercises/{exercise_id}")
def patch_daily_exercise(exercise_id: RecordId, payload: NamePatch, store: Store):
    return store.patch_exercise(
        exercise_id, payload.model_dump(exclude_unset=True), True
    )


@router.delete("/scheduled-exercises/{exercise_id}", status_code=204)
def delete_daily_exercise(exercise_id: RecordId, store: Store):
    store.delete_exercise(exercise_id, True)
    return Response(status_code=204)


@router.post("/scheduled-exercises/{exercise_id}/sets", status_code=201)
def add_daily_set(exercise_id: RecordId, payload: SetCreate, store: Store):
    return store.create_set(exercise_id, payload.model_dump(), True)


@router.put("/scheduled-exercises/{exercise_id}/set-order")
def order_daily_sets(exercise_id: RecordId, payload: Order, store: Store):
    store.order_children(exercise_id, payload.ids, "sets", True)
    return payload


@router.patch("/scheduled-sets/{set_id}")
def patch_daily_set(set_id: RecordId, payload: SetPatch, store: Store):
    return store.patch_set(set_id, payload.model_dump(exclude_unset=True), True)


@router.delete("/scheduled-sets/{set_id}", status_code=204)
def delete_daily_set(set_id: RecordId, store: Store):
    store.delete_set(set_id, True)
    return Response(status_code=204)


@router.get("/notes/{day}")
def note(day: CalendarDate, store: Store):
    return store.note(day.isoformat())


@router.patch("/notes/{day}")
def patch_note(day: CalendarDate, payload: NotePatch, store: Store):
    return store.patch_note(day.isoformat(), payload.model_dump(exclude_unset=True))
