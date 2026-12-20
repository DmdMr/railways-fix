from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ShipmentTaskCreate(BaseModel):
    title: str
    operation_type: str = "loading"  # loading | unloading | shunting
    status: str = "planned"          # planned | in_progress | delayed | completed
    department_id: int | None = None
    work_front_id: int | None = None
    assigned_user_id: int | None = None
    wagon_count: int = 1
    planned_start: datetime | None = None
    planned_end: datetime | None = None
    notes: str | None = None


class ShipmentTaskUpdate(BaseModel):
    title: str | None = None
    operation_type: str | None = None
    status: str | None = None
    department_id: int | None = None
    work_front_id: int | None = None
    assigned_user_id: int | None = None
    wagon_count: int | None = None
    planned_start: datetime | None = None
    planned_end: datetime | None = None
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    notes: str | None = None


class ShipmentTaskRead(BaseModel):
    id: int
    title: str
    operation_type: str
    status: str
    department_id: int | None = None
    work_front_id: int | None = None
    assigned_user_id: int | None = None
    wagon_count: int
    planned_start: datetime | None = None
    planned_end: datetime | None = None
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    notes: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)