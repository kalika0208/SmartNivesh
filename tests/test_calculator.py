import pytest

from app.services import calculator_service as calc


def test_lump_sum():
    r = calc.lump_sum(100000, 10, 2)
    assert r["future_value"] == pytest.approx(121000.0)
    assert r["gain"] == pytest.approx(21000.0)


def test_sip_matches_formula():
    # 5000/month, 12% a year, 10 years (annuity-due formula)
    r = calc.sip(5000, 12, 10)
    i, n = 0.01, 120
    expected = 5000 * (((1 + i) ** n - 1) / i) * (1 + i)
    assert r["future_value"] == pytest.approx(round(expected, 2))
    assert r["invested"] == 600000


def test_sip_zero_rate():
    assert calc.sip(1000, 0, 1)["future_value"] == 12000
