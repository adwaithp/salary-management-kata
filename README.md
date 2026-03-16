# Incubyte Salary Management API

A RESTful API for managing employee records and salary calculations, built with FastAPI and SQLite.

## Tech Stack

- **Python 3.12**
- **FastAPI** — API framework
- **SQLAlchemy** — ORM
- **SQLite** — Database (via `salary.db`)
- **Pydantic v2** — Request/response validation
- **pytest** — Test runner

## Setup

```bash
# Clone and enter the project
git clone https://github.com/adwaithp/salary-management-kata.git

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

## Running Tests

```bash
pytest tests/ -v
```

All 37 tests should pass. Tests use an isolated `test.db` file that is created and torn down per test.

## API Reference

### Employee CRUD

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/employees` | Create an employee |
| `GET` | `/employees` | List all employees |
| `GET` | `/employees/{id}` | Get employee by ID |
| `PATCH` | `/employees/{id}` | Partial update |
| `DELETE` | `/employees/{id}` | Delete employee |

**Employee fields:**

| Field | Type | Constraints |
|-------|------|-------------|
| `full_name` | string | required |
| `job_title` | string | required |
| `country` | string | required |
| `salary` | float | required, > 0 |

**Create example:**

```bash
curl -X POST http://localhost:8000/employees \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Jane Doe", "job_title": "Engineer", "country": "India", "salary": 80000}'
```

**Response:**
```json
{
  "id": 1,
  "full_name": "Jane Doe",
  "job_title": "Engineer",
  "country": "India",
  "salary": 80000.0
}
```

---

### Salary Calculation

**`GET /employees/{id}/salary-breakdown`**

Returns gross salary, TDS deduction, and net salary for a given employee.

**Deduction rules:**

| Country | TDS Rate |
|---------|----------|
| India | 10% of gross |
| United States | 12% of gross |
| All others | 0% (net = gross) |

**Example response:**
```json
{
  "employee_id": 1,
  "gross_salary": 80000.0,
  "tds": 8000.0,
  "net_salary": 72000.0
}
```

---

### Salary Metrics

**`GET /metrics/salary/by-country?country=India`**

Returns min, max, and average salary for all employees in a country.

```json
{
  "country": "India",
  "min_salary": 60000.0,
  "max_salary": 120000.0,
  "avg_salary": 90000.0
}
```

**`GET /metrics/salary/by-job-title?job_title=Engineer`**

Returns average salary for all employees with a given job title.

```json
{
  "job_title": "Engineer",
  "avg_salary": 95000.0
}
```

Both metrics endpoints return `404` if no matching records are found.

---

## Project Structure

```
salary-kata/
├── app/
│   ├── main.py        # FastAPI app and route definitions
│   ├── models.py      # SQLAlchemy Employee model
│   ├── schemas.py     # Pydantic request/response schemas
│   ├── crud.py        # Database operations
│   ├── salary.py      # Deduction rules and net salary logic
│   └── database.py    # Engine, session, Base setup
├── tests/
│   ├── conftest.py              # Test DB setup and fixtures
│   ├── test_employees.py        # CRUD integration tests
│   ├── test_salary_endpoints.py # Salary breakdown and metrics tests
│   └── test_salary_logic.py     # Unit tests for salary calculation
├── requirements.txt
└── README.md
```