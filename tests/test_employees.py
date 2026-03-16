import pytest


EMPLOYEE_PAYLOAD = {
    "full_name": "Adwaith Kumar",
    "job_title": "Backend Engineer",
    "country": "India",
    "salary": 90000.0,
}


class TestCreateEmployee:
    def test_create_employee_returns_201(self, client):
        res = client.post("/employees", json=EMPLOYEE_PAYLOAD)
        assert res.status_code == 201

    def test_create_employee_returns_data(self, client):
        res = client.post("/employees", json=EMPLOYEE_PAYLOAD)
        data = res.json()
        assert data["full_name"] == "Adwaith Kumar"
        assert data["job_title"] == "Backend Engineer"
        assert data["country"] == "India"
        assert data["salary"] == 90000.0
        assert "id" in data

    def test_create_employee_missing_name_returns_422(self, client):
        payload = {**EMPLOYEE_PAYLOAD, "full_name": ""}
        res = client.post("/employees", json=payload)
        assert res.status_code == 422

    def test_create_employee_missing_fields_returns_422(self, client):
        res = client.post("/employees", json={"full_name": "John"})
        assert res.status_code == 422

    def test_create_employee_negative_salary_returns_422(self, client):
        payload = {**EMPLOYEE_PAYLOAD, "salary": -1000}
        res = client.post("/employees", json=payload)
        assert res.status_code == 422

    def test_create_employee_zero_salary_returns_422(self, client):
        payload = {**EMPLOYEE_PAYLOAD, "salary": 0}
        res = client.post("/employees", json=payload)
        assert res.status_code == 422


class TestGetEmployee:
    def test_get_existing_employee(self, client):
        created = client.post("/employees", json=EMPLOYEE_PAYLOAD).json()
        res = client.get(f"/employees/{created['id']}")
        assert res.status_code == 200
        assert res.json()["id"] == created["id"]

    def test_get_nonexistent_employee_returns_404(self, client):
        res = client.get("/employees/9999")
        assert res.status_code == 404

    def test_list_employees_empty(self, client):
        res = client.get("/employees")
        assert res.status_code == 200
        assert res.json() == []

    def test_list_employees_returns_all(self, client):
        client.post("/employees", json=EMPLOYEE_PAYLOAD)
        client.post("/employees", json={**EMPLOYEE_PAYLOAD, "full_name": "Jane Doe"})
        res = client.get("/employees")
        assert len(res.json()) == 2


class TestUpdateEmployee:
    def test_patch_employee_name(self, client):
        created = client.post("/employees", json=EMPLOYEE_PAYLOAD).json()
        res = client.patch(f"/employees/{created['id']}", json={"full_name": "New Name"})
        assert res.status_code == 200
        assert res.json()["full_name"] == "New Name"

    def test_patch_employee_salary(self, client):
        created = client.post("/employees", json=EMPLOYEE_PAYLOAD).json()
        res = client.patch(f"/employees/{created['id']}", json={"salary": 120000.0})
        assert res.status_code == 200
        assert res.json()["salary"] == 120000.0

    def test_patch_nonexistent_employee_returns_404(self, client):
        res = client.patch("/employees/9999", json={"salary": 50000})
        assert res.status_code == 404

    def test_patch_preserves_unchanged_fields(self, client):
        created = client.post("/employees", json=EMPLOYEE_PAYLOAD).json()
        client.patch(f"/employees/{created['id']}", json={"salary": 50000.0})
        res = client.get(f"/employees/{created['id']}")
        assert res.json()["full_name"] == EMPLOYEE_PAYLOAD["full_name"]
        assert res.json()["country"] == EMPLOYEE_PAYLOAD["country"]


class TestDeleteEmployee:
    def test_delete_employee_returns_204(self, client):
        created = client.post("/employees", json=EMPLOYEE_PAYLOAD).json()
        res = client.delete(f"/employees/{created['id']}")
        assert res.status_code == 204

    def test_deleted_employee_no_longer_retrievable(self, client):
        created = client.post("/employees", json=EMPLOYEE_PAYLOAD).json()
        client.delete(f"/employees/{created['id']}")
        res = client.get(f"/employees/{created['id']}")
        assert res.status_code == 404

    def test_delete_nonexistent_employee_returns_404(self, client):
        res = client.delete("/employees/9999")
        assert res.status_code == 404
