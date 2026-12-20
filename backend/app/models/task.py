from datetime import date, datetime, time, timedelta
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Interval,
    Numeric,
    String,
    Text,
    Time,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="dispatcher", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class ShipmentTask(Base):
    __tablename__ = "shipment_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_date: Mapped[date] = mapped_column(Date, nullable=False)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"), nullable=False)
    work_front_id: Mapped[int | None] = mapped_column(ForeignKey("work_fronts.id"), nullable=True)

    scheduled_time_start: Mapped[time | None] = mapped_column(Time, nullable=True)
    scheduled_time_end: Mapped[time | None] = mapped_column(Time, nullable=True)
    scheduled_duration: Mapped[timedelta | None] = mapped_column(Interval, nullable=True)

    fact_start: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    fact_end: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    fact_duration: Mapped[timedelta | None] = mapped_column(Interval, nullable=True)

    schedule_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    duration_status: Mapped[str | None] = mapped_column(String(32), nullable=True)

    plan_wagons: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fact_wagons: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    execution_percentage: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    wagon_status: Mapped[str | None] = mapped_column(String(32), nullable=True)

    is_rzd_checked: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_single_batch: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_acts_filled: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    is_wagon_ready: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    task_status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)
    cancel_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    cancel_department: Mapped[str | None] = mapped_column(String(64), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    updated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    wagon_details = relationship("TaskWagonDetail", back_populates="task", cascade="all, delete-orphan")
    delay_reasons = relationship("TaskDelayReason", back_populates="task", cascade="all, delete-orphan")


class TaskWagonDetail(Base):
    __tablename__ = "task_wagon_details"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("shipment_tasks.id"), nullable=False)
    wagon_type_id: Mapped[int] = mapped_column(ForeignKey("wagon_types.id"), nullable=False)
    plan_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fact_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    percentage: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)

    task = relationship("ShipmentTask", back_populates="wagon_details")


class TaskDelayReason(Base):
    __tablename__ = "task_delay_reasons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("shipment_tasks.id"), nullable=False)
    reason_id: Mapped[int] = mapped_column(ForeignKey("delay_reasons.id"), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)

    task = relationship("ShipmentTask", back_populates="delay_reasons")