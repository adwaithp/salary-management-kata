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
git clone <repo-url>
cd salary-kata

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

## TDD Approach

Development followed a strict red → green → refactor loop:

1. **Red** — Wrote failing tests for each feature before any implementation (CRUD, salary breakdown, metrics).
2. **Green** — Implemented the minimal code to make tests pass: models, schemas, CRUD functions, endpoints.
3. **Refactor** — Extracted salary logic into `salary.py`, separated concerns across modules, cleaned up fixture isolation in conftest.

Commit history reflects this progression.

---

## Implementation Details

### AI Usage

AI (Claude) was used throughout this exercise, intentionally and transparently:

- **Scaffolding** — Initial project structure (FastAPI app layout, SQLAlchemy setup, conftest pattern) was generated with AI assistance, then reviewed and adjusted.
- **Test generation** — AI helped draft test cases for edge cases (zero salary, missing fields, 404s, metrics with single vs. multiple employees). All tests were reviewed for correctness and intent before committing.
- **Debugging** — The primary bug (in-memory SQLite creating isolated connections per session, causing "no such table" failures in tests) was diagnosed with AI help. The fix — switching to a file-based `test.db` with proper fixture ordering — was implemented and verified manually.
- **Documentation** — This README was drafted with AI and edited for accuracy.

The intent was to use AI as a senior pair programmer: fast at boilerplate, useful for spotting patterns, but requiring human judgment on correctness, trade-offs, and production readiness.

### Design Decisions

- **PATCH over PUT** for updates — supports partial updates without requiring all fields; uses `exclude_none=True` when applying changes.
- **Salary validation at schema level** — `gt=0` constraint on Pydantic schema; invalid values return `422` before hitting the database.
- **TDS rounding** — Deduction amounts are rounded to 2 decimal places to avoid floating-point noise in responses.
- **404 on missing metrics** — Rather than returning zeros or empty objects for unknown countries/job titles, the API returns `404` to distinguish "no data" from "data with zero values".
