from datetime import date, datetime, time

from app.database import SessionLocal
from app.models import DelayReason, Department, ShipmentTask, User, WagonType, WorkFront


def run_seed():
    db = SessionLocal()
    try:
        if db.query(Department).first():
            print("Database already seeded.")
            return

        dept1 = Department(name="Rolling Mill #1", code="RM-1", is_active=True)
        dept2 = Department(name="Raw Materials Yard", code="RMY", is_active=True)
        db.add_all([dept1, dept2])
        db.flush()

        wf1 = WorkFront(
            department_id=dept1.id,
            name="Loading Bay A",
            tracks="1,2",
            is_active=True,
        )
        wf2 = WorkFront(
            department_id=dept2.id,
            name="Track 4 Unloading",
            tracks="4",
            is_active=True,
        )
        db.add_all([wf1, wf2])
        db.flush()

        wt1 = WagonType(name="Gondola Car", code="GND", is_active=True)
        wt2 = WagonType(name="Flatcar", code="FLT", is_active=True)
        wt3 = WagonType(name="Covered Hopper", code="HOP", is_active=True)
        db.add_all([wt1, wt2, wt3])

        dr1 = DelayReason(category="shunting", text="Locomotive unavailable", is_active=True)
        dr2 = DelayReason(category="infrastructure", text="Track occupancy", is_active=True)
        dr3 = DelayReason(category="technical", text="Wagon inspection hold", is_active=True)
        db.add_all([dr1, dr2, dr3])

        user1 = User(
            username="agromov",
            password_hash="dev-placeholder-hash",
            role="dispatcher",
            is_active=True,
        )
        user2 = User(
            username="esokolova",
            password_hash="dev-placeholder-hash",
            role="yard_master",
            is_active=True,
        )
        db.add_all([user1, user2])
        db.flush()

        now = datetime.now()
        task1 = ShipmentTask(
            task_date=date.today(),
            department_id=dept1.id,
            work_front_id=wf1.id,
            scheduled_time_start=time(8, 0),
            scheduled_time_end=time(10, 0),
            scheduled_duration=120,
            schedule_status="on_time",
            duration_status="normal",
            plan_wagons=6,
            fact_wagons=4,
            execution_percentage=67,
            wagon_status="loading",
            is_rzd_checked=True,
            is_single_batch=False,
            is_acts_filled=False,
            is_wagon_ready=True,
            task_status="in_progress",
            created_by=user1.id,
            updated_by=user1.id,
            is_deleted=False,
        )
        task2 = ShipmentTask(
            task_date=date.today(),
            department_id=dept2.id,
            work_front_id=wf2.id,
            scheduled_time_start=time(11, 0),
            scheduled_time_end=time(12, 30),
            scheduled_duration=90,
            schedule_status="planned",
            duration_status="normal",
            plan_wagons=4,
            fact_wagons=0,
            execution_percentage=0,
            wagon_status="waiting",
            is_rzd_checked=False,
            is_single_batch=True,
            is_acts_filled=False,
            is_wagon_ready=False,
            task_status="planned",
            created_by=user2.id,
            updated_by=user2.id,
            is_deleted=False,
        )
        db.add_all([task1, task2])
        db.commit()
        print("Seeded RailFlow database successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()