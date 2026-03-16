from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import engine, get_db, Base
from app import models, crud
from app.schemas import (
    EmployeeCreate,
    EmployeeOut,
    EmployeeUpdate,
    SalaryBreakdown,
    CountryMetrics,
    JobTitleMetrics,
)
from app.salary import calculate_net_salary

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Salary Management API", version="1.0.0")


# ── Employee CRUD ────────────────────────────────────────────────────────────

@app.post("/employees", response_model=EmployeeOut, status_code=201, tags=["Employees"])
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db)):
    return crud.create_employee(db, data)


@app.get("/employees", response_model=list[EmployeeOut], tags=["Employees"])
def list_employees(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_all_employees(db, skip=skip, limit=limit)


@app.get("/employees/{employee_id}", response_model=EmployeeOut, tags=["Employees"])
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    emp = crud.get_employee(db, employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp


@app.patch("/employees/{employee_id}", response_model=EmployeeOut, tags=["Employees"])
def update_employee(employee_id: int, data: EmployeeUpdate, db: Session = Depends(get_db)):
    emp = crud.update_employee(db, employee_id, data)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp


@app.delete("/employees/{employee_id}", status_code=204, tags=["Employees"])
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_employee(db, employee_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Employee not found")


# ── Salary Calculation ───────────────────────────────────────────────────────

@app.get(
    "/employees/{employee_id}/salary-breakdown",
    response_model=SalaryBreakdown,
    tags=["Salary"],
)
def salary_breakdown(employee_id: int, db: Session = Depends(get_db)):
    emp = crud.get_employee(db, employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    breakdown = calculate_net_salary(emp.salary, emp.country)
    return SalaryBreakdown(
        employee_id=emp.id,
        gross_salary=emp.salary,
        **breakdown,
    )


# ── Salary Metrics ───────────────────────────────────────────────────────────

@app.get(
    "/metrics/salary/by-country",
    response_model=CountryMetrics,
    tags=["Metrics"],
)
def salary_by_country(country: str, db: Session = Depends(get_db)):
    metrics = crud.get_salary_metrics_by_country(db, country)
    if not metrics:
        raise HTTPException(
            status_code=404, detail=f"No employees found for country: {country}"
        )
    return metrics


@app.get(
    "/metrics/salary/by-job-title",
    response_model=JobTitleMetrics,
    tags=["Metrics"],
)
def salary_by_job_title(job_title: str, db: Session = Depends(get_db)):
    metrics = crud.get_avg_salary_by_job_title(db, job_title)
    if not metrics:
        raise HTTPException(
            status_code=404, detail=f"No employees found for job title: {job_title}"
        )
    return metrics
