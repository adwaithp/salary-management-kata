import enum
from sqlalchemy import Column, Integer, String, Float, Enum
from app.database import Base


class Country(str, enum.Enum):
    INDIA = "India"
    US = "United States"
    OTHER = "Other"


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    job_title = Column(String, nullable=False)
    country = Column(Enum(Country), nullable=False)
    salary = Column(Float, nullable=False)