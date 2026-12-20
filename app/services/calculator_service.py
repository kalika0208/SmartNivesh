"""SIP and lump-sum calculators (plain compound-interest maths)."""


def lump_sum(principal: float, annual_rate_percent: float, years: float) -> dict:
    """FV = P * (1 + r) ^ n   (annual compounding)"""
    r = annual_rate_percent / 100
    future_value = principal * (1 + r) ** years
    return _result(principal, future_value)


def sip(monthly_amount: float, annual_rate_percent: float, years: float) -> dict:
    """Classic SIP maturity formula (investment at the start of each month):

    FV = P * [ ((1 + i)^n - 1) / i ] * (1 + i)
    where i = monthly rate and n = number of months.
    """
    n = round(years * 12)
    i = annual_rate_percent / 100 / 12
    if i == 0:
        future_value = monthly_amount * n
    else:
        future_value = monthly_amount * (((1 + i) ** n - 1) / i) * (1 + i)
    return _result(monthly_amount * n, future_value)


def _result(invested: float, future_value: float) -> dict:
    return {
        "invested": round(invested, 2),
        "future_value": round(future_value, 2),
        "gain": round(future_value - invested, 2),
    }
