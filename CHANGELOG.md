# Changelog

All notable changes to this project are documented here. Headings are per date, newest first.

## 2026-12-29

### Added
- `pyproject.toml` with pytest `pythonpath = ["."]` so `pytest tests/` works directly as documented.
- `tests/test_risk_engine.py` with 7 hand-checked unit tests for `validate_dataset`, `calculate_lcr`, `calculate_nsfr`, `apply_stress`, strict JSON float conversion, and FastAPI report sanitization.
- `CHANGELOG.md`, `docs/decisions.md`, `docs/prompts/README.md`, and `docs/prompts/2026-12-29_codebase-cleanup-tech-debt.md`.

### Changed
- Vectorized `calculate_nsfr()` in `reporting_engine/liquidity_metrics.py` using pandas boolean masks (preserves exact weights and results).
- Optimized `CashflowCalculator::calculate_all()` in `cashflow_engine/src/cashflow_calculator.cpp` to pass `[start, end)` indices instead of copying sub-vectors twice, and pre-allocated output vectors with `reserve()`.
- Computed `std::pow(1.0 + r, n)` once per loan in `calculate_loan_cashflows()`.
- Reused `shared.utils.io.save_dataframe` in `data_platform/generator.py` and `load_dataframe` in `api/main.py`; converted numpy scalars to built-in Python types in `generator.py`.
- Extracted `_coerce_date()` in `data_platform/validator.py` and moved `shared.utils.io` import to top-level.
- Wired `response_model=StageResponse` on all five `/api/run/*` endpoints in `api/main.py` and resolved paths relative to `ROOT_DIR`.
- Updated `run.sh` to use `set -euo pipefail`, detect `python` or `python3`, and show accurate `[1/5]`–`[5/5]` step labels.
- Updated `environment.yml` to include `fastapi` and `uvicorn`, and noted `gxx_linux-64` is Linux-only.
- Updated `.gitignore` to ignore `.venv/` and `.pytest_cache/`.
- Updated `README.md` to accurately reflect the 5-stage pipeline, existing FastAPI server and dashboard UI, setup notes, and current MVP limitations.

### Fixed
- `cashflow_engine/src/cashflow_calculator.cpp`: guarded `std::thread::hardware_concurrency()` with `std::max<size_t>(1, ...)` to prevent division by zero when it returns `0`, returned early on empty input, and guarded `r == 0.0` in loan EMI calculation to prevent `0/0` `NaN`.
- `cashflow_engine/src/main.cpp`: checked `!out.is_open()` before writing, stripped trailing `\r` for CRLF CSVs, and caught `std::stod` exceptions to skip malformed rows instead of crashing.
- `api/main.py`: sanitized non-finite floats (`inf`/`nan`) to `None` in `GET /api/data/reports` (previously raised `ValueError: Out of range float values are not JSON compliant: inf` when `period_1` had zero deposit outflows); replaced hardcoded `"python"` with `sys.executable`.
- `stress_testing/scenario_runner.py`: fixed invalid return type annotation `-> (pd.DataFrame, pd.DataFrame)` and converted non-finite values to `None` with `allow_nan=False` so `stress_results.json` is strict JSON.
- `data_platform/validator.py`: caught `(ValidationError, ValueError, TypeError)` when coercing malformed date strings instead of crashing the validation loop.
- `frontend/app.js`: fixed `STRAT-TO-FINISH` typo, replaced duplicate `run-reporting-btn` handler + blind `setTimeout(..., 1000)` with `await executeStep(...)`, and replaced dynamic `innerHTML` interpolation with safe `textContent` and `formatMetric()`.

### Removed
- Unused imports: `List` (`data_platform/validator.py`), `Dict` and `Any` (`stress_testing/models.py`), `numpy` (`stress_testing/scenario_runner.py`), `pytest` and `ValidationError` (`tests/test_data_generation.py`), and `<iostream>` (`cashflow_engine/src/cashflow_calculator.cpp`).
