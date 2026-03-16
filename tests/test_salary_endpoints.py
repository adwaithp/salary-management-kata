import pytest


def create_emp(client, **kwargs):
    payload = {
        "full_name": "Test User",
        "job_title": "Engineer",
        "country": "India",
        "salary": 100_000.0,
        **kwargs,
    }
    return client.post("/employees", json=payload).json()


class TestSalaryBreakdown:
    def test_india_breakdown(self, client):
        emp = create_emp(client, country="India", salary=100_000)
        res = client.get(f"/employees/{emp['id']}/salary-breakdown")
        assert res.status_code == 200
        data = res.json()
        assert data["gross_salary"] == 100_000.0
        assert data["tds_rate"] == 0.10
        assert data["tds_amount"] == 10_000.0
        assert data["net_salary"] == 90_000.0

    def test_us_breakdown(self, client):
        emp = create_emp(client, country="United States", salary=50_000)
        res = client.get(f"/employees/{emp['id']}/salary-breakdown")
        assert res.status_code == 200
        data = res.json()
        assert data["tds_rate"] == 0.12
        assert data["tds_amount"] == 6_000.0
        assert data["net_salary"] == 44_000.0

    def test_other_country_no_deductions(self, client):
        emp = create_emp(client, country="Germany", salary=80_000)
        res = client.get(f"/employees/{emp['id']}/salary-breakdown")
        assert res.status_code == 200
        data = res.json()
        assert data["tds_rate"] == 0.0
        assert data["tds_amount"] == 0.0
        assert data["net_salary"] == 80_000.0

    def test_breakdown_includes_employee_id(self, client):
        emp = create_emp(client)
        res = client.get(f"/employees/{emp['id']}/salary-breakdown")
        assert res.json()["employee_id"] == emp["id"]

    def test_breakdown_nonexistent_employee_returns_404(self, client):
        res = client.get("/employees/9999/salary-breakdown")
        assert res.status_code == 404


class TestCountryMetrics:
    def test_country_metrics_basic(self, client):
        create_emp(client, country="India", salary=50_000)
        create_emp(client, country="India", salary=100_000)
        create_emp(client, country="India", salary=75_000)
        res = client.get("/metrics/salary/by-country?country=India")
        assert res.status_code == 200
        data = res.json()
        assert data["min_salary"] == 50_000.0
        assert data["max_salary"] == 100_000.0
        assert data["avg_salary"] == 75_000.0

    def test_country_metrics_single_employee(self, client):
        create_emp(client, country="Australia", salary=120_000)
        res = client.get("/metrics/salary/by-country?country=Australia")
        assert res.status_code == 200
        data = res.json()
        assert data["min_salary"] == data["max_salary"] == data["avg_salary"] == 120_000.0

    def test_country_metrics_not_found_returns_404(self, client):
        res = client.get("/metrics/salary/by-country?country=Narnia")
        assert res.status_code == 404

    def test_country_metrics_excludes_other_countries(self, client):
        create_emp(client, country="India", salary=100_000)
        create_emp(client, country="United States", salary=200_000)
        res = client.get("/metrics/salary/by-country?country=India")
        data = res.json()
        assert data["max_salary"] == 100_000.0


class TestJobTitleMetrics:
    def test_avg_salary_by_job_title(self, client):
        create_emp(client, job_title="Engineer", salary=80_000)
        create_emp(client, job_title="Engineer", salary=120_000)
        res = client.get("/metrics/salary/by-job-title?job_title=Engineer")
        assert res.status_code == 200
        data = res.json()
        assert data["job_title"] == "Engineer"
        assert data["avg_salary"] == 100_000.0

    def test_avg_salary_single_employee(self, client):
        create_emp(client, job_title="CTO", salary=300_000)
        res = client.get("/metrics/salary/by-job-title?job_title=CTO")
        assert res.json()["avg_salary"] == 300_000.0

    def test_job_title_not_found_returns_404(self, client):
        res = client.get("/metrics/salary/by-job-title?job_title=Astronaut")
        assert res.status_code == 404

    def test_avg_salary_is_only_for_given_title(self, client):
        create_emp(client, job_title="Engineer", salary=80_000)
        create_emp(client, job_title="Manager", salary=150_000)
        res = client.get("/metrics/salary/by-job-title?job_title=Engineer")
        assert res.json()["avg_salary"] == 80_000.0
