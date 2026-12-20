from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ShipmentTask
from app.schemas import ShipmentTaskCreate, ShipmentTaskRead, ShipmentTaskUpdate

router = APIRouter(prefix="/api/tasks", tags=["Shipment Tasks"])


@router.get("", response_model=list[ShipmentTaskRead])
def list_tasks(
    status_filter: str | None = Query(default=None, alias="status"),
    department_id: int | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(ShipmentTask).order_by(ShipmentTask.id.desc())
    if status_filter:
        stmt = stmt.where(ShipmentTask.status == status_filter)
    if department_id is not None:
        stmt = stmt.where(ShipmentTask.department_id == department_id)
    return db.scalars(stmt).all()


@router.post("", response_model=ShipmentTaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: ShipmentTaskCreate, db: Session = Depends(get_db)):
    task = ShipmentTask(**payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=ShipmentTaskRead)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(ShipmentTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=ShipmentTaskRead)
def update_task(task_id: int, payload: ShipmentTaskUpdate, db: Session = Depends(get_db)):
    task = db.get(ShipmentTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(ShipmentTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()