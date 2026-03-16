from app.models import Country

DEDUCTION_RULES: dict[Country, float] = {
    Country.INDIA: 0.10,
    Country.US: 0.12,
    Country.OTHER: 0.0,
}


def get_tds_rate(country: Country) -> float:
    return DEDUCTION_RULES.get(country, 0.0)


def calculate_net_salary(gross: float, country: Country) -> dict:
    rate = get_tds_rate(country)
    tds_amount = round(gross * rate, 2)
    net = round(gross - tds_amount, 2)
    return {
        "tds_rate": rate,
        "tds_amount": tds_amount,
        "net_salary": net,
    }