from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DelayReason, Department, User, WagonType, WorkFront
from app.schemas import (
    DelayReasonCreate,
    DelayReasonRead,
    DepartmentCreate,
    DepartmentRead,
    UserCreate,
    UserRead,
    WagonTypeCreate,
    WagonTypeRead,
    WorkFrontCreate,
    WorkFrontRead,
)

router = APIRouter(prefix="/api/references", tags=["References"])


@router.get("/departments", response_model=list[DepartmentRead])
def list_departments(db: Session = Depends(get_db)):
    return db.scalars(select(Department).order_by(Department.id)).all()


@router.post("/departments", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
def create_department(payload: DepartmentCreate, db: Session = Depends(get_db)):
    obj = Department(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/work-fronts", response_model=list[WorkFrontRead])
def list_work_fronts(db: Session = Depends(get_db)):
    return db.scalars(select(WorkFront).order_by(WorkFront.id)).all()


@router.post("/work-fronts", response_model=WorkFrontRead, status_code=status.HTTP_201_CREATED)
def create_work_front(payload: WorkFrontCreate, db: Session = Depends(get_db)):
    obj = WorkFront(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/wagon-types", response_model=list[WagonTypeRead])
def list_wagon_types(db: Session = Depends(get_db)):
    return db.scalars(select(WagonType).order_by(WagonType.id)).all()


@router.post("/wagon-types", response_model=WagonTypeRead, status_code=status.HTTP_201_CREATED)
def create_wagon_type(payload: WagonTypeCreate, db: Session = Depends(get_db)):
    obj = WagonType(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/delay-reasons", response_model=list[DelayReasonRead])
def list_delay_reasons(db: Session = Depends(get_db)):
    return db.scalars(select(DelayReason).order_by(DelayReason.id)).all()


@router.post("/delay-reasons", response_model=DelayReasonRead, status_code=status.HTTP_201_CREATED)
def create_delay_reason(payload: DelayReasonCreate, db: Session = Depends(get_db)):
    obj = DelayReason(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/users", response_model=list[UserRead])
def list_users(db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.id)).all()


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    obj = User(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj