import pytest
from app.salary import calculate_net_salary, get_tds_rate


class TestTdsRate:
    def test_india_tds_rate_is_10_percent(self):
        assert get_tds_rate("India") == 0.10

    def test_us_tds_rate_is_12_percent(self):
        assert get_tds_rate("United States") == 0.12

    def test_other_country_has_zero_tds(self):
        assert get_tds_rate("Germany") == 0.0
        assert get_tds_rate("Australia") == 0.0
        assert get_tds_rate("") == 0.0


class TestCalculateNetSalary:
    def test_india_deductions(self):
        result = calculate_net_salary(100_000, "India")
        assert result["tds_rate"] == 0.10
        assert result["tds_amount"] == 10_000.0
        assert result["net_salary"] == 90_000.0

    def test_us_deductions(self):
        result = calculate_net_salary(50_000, "United States")
        assert result["tds_rate"] == 0.12
        assert result["tds_amount"] == 6_000.0
        assert result["net_salary"] == 44_000.0

    def test_other_country_no_deductions(self):
        result = calculate_net_salary(80_000, "Canada")
        assert result["tds_rate"] == 0.0
        assert result["tds_amount"] == 0.0
        assert result["net_salary"] == 80_000.0

    def test_fractional_salary_rounds_correctly(self):
        result = calculate_net_salary(33_333, "India")
        assert result["tds_amount"] == 3333.3
        assert result["net_salary"] == 29_999.7
