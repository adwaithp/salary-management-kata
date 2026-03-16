from pydantic import BaseModel, Field


class EmployeeCreate(BaseModel):
    full_name: str = Field(..., min_length=1)
    job_title: str = Field(..., min_length=1)
    country: str = Field(..., min_length=1)
    salary: float = Field(..., gt=0)


class EmployeeUpdate(BaseModel):
    full_name: str | None = Field(None, min_length=1)
    job_title: str | None = Field(None, min_length=1)
    country: str | None = Field(None, min_length=1)
    salary: float | None = Field(None, gt=0)


class EmployeeOut(BaseModel):
    id: int
    full_name: str
    job_title: str
    country: str
    salary: float

    model_config = {"from_attributes": True}


class SalaryBreakdown(BaseModel):
    employee_id: int
    gross_salary: float
    tds_rate: float
    tds_amount: float
    net_salary: float


class CountryMetrics(BaseModel):
    country: str
    min_salary: float
    max_salary: float
    avg_salary: float


class JobTitleMetrics(BaseModel):
    job_title: str
    avg_salary: float
