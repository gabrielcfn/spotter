import re
from datetime import date
from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
MAX_INTEGER = (1 << 63) - 1
PositiveInt = Annotated[int, Field(strict=True, ge=1, le=MAX_INTEGER)]
Weight = Annotated[int, Field(strict=True, ge=0, le=MAX_INTEGER)]
Position = Annotated[int, Field(strict=True, ge=0, le=MAX_INTEGER)]


def calendar_date(value):
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return date.fromisoformat(value)
    raise ValueError("Use uma data real no formato YYYY-MM-DD.")


CalendarDate = Annotated[date, BeforeValidator(calendar_date)]


class Payload(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Patch(Payload):
    @model_validator(mode="after")
    def require_changes(self):
        if not self.model_fields_set:
            raise ValueError("Informe ao menos um campo.")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Campos enviados não podem ser nulos.")
        return self


class NamePatch(Patch):
    name: Name | None = None


class WorkoutCreate(Payload):
    name: Name | None = None


class SetCreate(Payload):
    reps: PositiveInt
    weight_kg: Weight


class SetPatch(Patch):
    reps: PositiveInt | None = None
    weight_kg: Weight | None = None


class ExerciseCreate(Payload):
    name: Name
    sets: list[SetCreate] = Field(default_factory=list)


class Order(Payload):
    ids: list[PositiveInt]


class ScheduleCreate(Payload):
    workout_id: PositiveInt
    date: CalendarDate


class SchedulePatch(Patch):
    name: Name | None = None
    date: CalendarDate | None = None
    position: Position | None = None


class NotePatch(Patch):
    original_text: str | None = None
    later_text: str | None = None
