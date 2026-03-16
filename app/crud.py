from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Employee
from app.schemas import EmployeeCreate, EmployeeUpdate


def create_employee(db: Session, data: EmployeeCreate) -> Employee:
    emp = Employee(**data.model_dump())
    db.add(emp)
    db.commit()
    db.refresh(emp)
    return emp


def get_employee(db: Session, employee_id: int) -> Employee | None:
    return db.query(Employee).filter(Employee.id == employee_id).first()


def get_all_employees(db: Session, skip: int = 0, limit: int = 100) -> list[Employee]:
    return db.query(Employee).offset(skip).limit(limit).all()


def update_employee(db: Session, employee_id: int, data: EmployeeUpdate) -> Employee | None:
    emp = get_employee(db, employee_id)
    if not emp:
        return None
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(emp, field, value)
    db.commit()
    db.refresh(emp)
    return emp


def delete_employee(db: Session, employee_id: int) -> bool:
    emp = get_employee(db, employee_id)
    if not emp:
        return False
    db.delete(emp)
    db.commit()
    return True


def get_salary_metrics_by_country(db: Session, country: str) -> dict | None:
    result = db.query(
        func.min(Employee.salary),
        func.max(Employee.salary),
        func.avg(Employee.salary),
    ).filter(Employee.country == country).first()

    if result[0] is None:
        return None

    return {
        "country": country,
        "min_salary": result[0],
        "max_salary": result[1],
        "avg_salary": round(result[2], 2),
    }


def get_avg_salary_by_job_title(db: Session, job_title: str) -> dict | None:
    result = db.query(func.avg(Employee.salary)).filter(
        Employee.job_title == job_title
    ).scalar()

    if result is None:
        return None

    return {
        "job_title": job_title,
        "avg_salary": round(result, 2),
    }
