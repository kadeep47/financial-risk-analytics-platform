from datetime import date
import json
import math
import pandas as pd
import pytest

from data_platform.validator import validate_dataset
from reporting_engine.liquidity_metrics import calculate_lcr, calculate_nsfr
from stress_testing.models import StressScenario
from stress_testing.scenario_runner import apply_stress, _to_json_float


def test_validate_dataset_coerces_dates_and_drops_invalid():
    df = pd.DataFrame([
        {
            "instrument_id": "inst-1",
            "instrument_type": "loan",
            "notional": 1000.0,
            "interest_rate": 0.05,
            "start_date": "2026-01-01",
            "maturity_date": pd.Timestamp("2031-01-01"),
            "payment_frequency": "monthly",
            "customer_segment": "retail",
        },
        {
            "instrument_id": "inst-bad-notional",
            "instrument_type": "loan",
            "notional": -50.0,
            "interest_rate": 0.05,
            "start_date": date(2026, 1, 1),
            "maturity_date": date(2031, 1, 1),
            "payment_frequency": "monthly",
            "customer_segment": "retail",
        },
        {
            "instrument_id": "inst-bad-date",
            "instrument_type": "deposit",
            "notional": 500.0,
            "interest_rate": 0.02,
            "start_date": "not-a-date",
            "maturity_date": date(2027, 1, 1),
            "payment_frequency": "monthly",
            "customer_segment": "corporate",
        },
    ])

    cleaned = validate_dataset(df)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["instrument_id"] == "inst-1"
    assert cleaned.iloc[0]["start_date"] == date(2026, 1, 1)
    assert cleaned.iloc[0]["maturity_date"] == date(2031, 1, 1)


def test_calculate_lcr_hand_checked_with_75pct_inflow_cap():
    # Basel III LCR 30-day inflow cap proxy: net_outflows = max(0, outflows - min(inflows, 0.75 * outflows))
    # Here outflows = 100000, inflows = 90000 -> capped inflows = 75000 -> net_outflows = 25000
    # Static HQLA = 50000 -> LCR = 50000 / 25000 = 2.0
    instruments = pd.DataFrame([
        {"instrument_id": "d1", "instrument_type": "deposit"},
        {"instrument_id": "l1", "instrument_type": "loan"},
        {"instrument_id": "b1", "instrument_type": "bond"},
    ])
    cashflows = pd.DataFrame([
        {"instrument_id": "d1", "date": "period_1", "total_amount": 100000.0},
        {"instrument_id": "l1", "date": "period_1", "total_amount": 60000.0},
        {"instrument_id": "b1", "date": "period_1", "total_amount": 30000.0},
        # Period 2 must be ignored for the 30-day LCR bucket
        {"instrument_id": "d1", "date": "period_2", "total_amount": 999999.0},
    ])

    report = calculate_lcr(cashflows, instruments)
    assert report["HQLA"].iloc[0] == pytest.approx(50000.0)
    assert report["Net Outflows (30D)"].iloc[0] == pytest.approx(25000.0)
    assert report["Ratio"].iloc[0] == pytest.approx(2.0)


def test_calculate_lcr_zero_outflows_returns_inf():
    instruments = pd.DataFrame([{"instrument_id": "l1", "instrument_type": "loan"}])
    cashflows = pd.DataFrame([{"instrument_id": "l1", "date": "period_1", "total_amount": 1000.0}])

    report = calculate_lcr(cashflows, instruments)
    assert report["Net Outflows (30D)"].iloc[0] == 0.0
    assert math.isinf(report["Ratio"].iloc[0])


def test_calculate_nsfr_hand_checked():
    # ASF: retail deposit = 1000 * 0.9 = 900; corporate deposit = 2000 * 0.5 = 1000 -> total ASF = 1900
    # RSF: retail loan = 1000 * 0.85 = 850; corporate loan = 500 * 1.0 = 500; bond = 400 * 0.5 = 200 -> total RSF = 1550
    instruments = pd.DataFrame([
        {"instrument_type": "deposit", "customer_segment": "retail", "notional": 1000.0},
        {"instrument_type": "deposit", "customer_segment": "corporate", "notional": 2000.0},
        {"instrument_type": "loan", "customer_segment": "retail", "notional": 1000.0},
        {"instrument_type": "loan", "customer_segment": "corporate", "notional": 500.0},
        {"instrument_type": "bond", "customer_segment": "corporate", "notional": 400.0},
    ])

    report = calculate_nsfr(instruments)
    assert report["ASF"].iloc[0] == pytest.approx(1900.0)
    assert report["RSF"].iloc[0] == pytest.approx(1550.0)
    assert report["Ratio"].iloc[0] == pytest.approx(1900.0 / 1550.0)


def test_apply_stress_does_not_mutate_inputs_and_applies_shocks():
    instruments = pd.DataFrame([
        {"instrument_id": "l1", "instrument_type": "loan"},
        {"instrument_id": "d1", "instrument_type": "deposit"},
        {"instrument_id": "b1", "instrument_type": "bond"},
    ])
    cashflows = pd.DataFrame([
        {"instrument_id": "l1", "date": "period_1", "total_amount": 100.0},
        {"instrument_id": "d1", "date": "period_1", "total_amount": 200.0},
        {"instrument_id": "b1", "date": "period_1", "total_amount": 50.0},
    ])
    scenario = StressScenario(deposit_runoff=0.25, loan_default=0.10, interest_rate_shock=0.0)

    cf_s, inst_s = apply_stress(cashflows, instruments, scenario)

    # Inputs untouched
    assert cashflows.loc[0, "total_amount"] == 100.0
    assert cashflows.loc[1, "total_amount"] == 200.0
    assert inst_s.equals(instruments)

    # Stressed amounts
    assert cf_s.loc[0, "total_amount"] == pytest.approx(90.0)
    assert cf_s.loc[1, "total_amount"] == pytest.approx(250.0)
    assert cf_s.loc[2, "total_amount"] == pytest.approx(50.0)


def test_to_json_float_produces_strict_json():
    payload = {
        "finite": _to_json_float(1.5),
        "infinite": _to_json_float(float("inf")),
        "nan": _to_json_float(float("nan")),
    }
    encoded = json.dumps(payload, allow_nan=False)
    decoded = json.loads(encoded)
    assert decoded == {"finite": 1.5, "infinite": None, "nan": None}


def test_api_sanitize_records_replaces_non_finite_floats():
    from api.main import _sanitize_records

    rows = _sanitize_records([
        {"Metric": "LCR", "Ratio": float("inf")},
        {"Metric": "NSFR", "Ratio": 0.42},
        {"Metric": "Bad", "Ratio": float("nan")},
    ])
    assert rows == [
        {"Metric": "LCR", "Ratio": None},
        {"Metric": "NSFR", "Ratio": 0.42},
        {"Metric": "Bad", "Ratio": None},
    ]
