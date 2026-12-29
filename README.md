# Financial Risk Analytics Platform (Basel III + ALM)

A synthetic Asset Liability Management (ALM) and liquidity risk analytics pipeline that generates schema-validated balance-sheet data, schedules and amortises cashflows in a multi-threaded C++17 engine, computes simplified Basel III liquidity ratio proxies (LCR and NSFR) in Python, and runs stress scenarios. All data is synthetic.

## Architecture
- **Data Platform** (`data_platform/`): Generates and Pydantic-validates synthetic instrument data (loans, bonds, deposits).
- **Cashflow Engine (C++17)** (`cashflow_engine/`): Multi-threaded C++ engine that schedules and amortises cashflows for each instrument type, wrapped by `cashflow_engine/runner.py`.
- **Reporting Engine (Python)** (`reporting_engine/`): Computes simplified LCR and NSFR proxy ratios using pandas.
- **Stress Testing Engine (Python)** (`stress_testing/`): Applies `deposit_runoff` and `loan_default` shocks from `shared/configs/scenarios.json` to measure LCR sensitivity. (`interest_rate_shock` is currently a reserved schema field and not yet applied.)
- **API & Dashboard** (`api/main.py`, `frontend/`): FastAPI server exposing `/api/run/*` and `/api/data/*` endpoints and serving the static dashboard at `/ui`.

## Setup
Using Conda:
```bash
conda env create -f environment.yml
conda activate financial_risk
```
> **Note:** `environment.yml` lists `gxx_linux-64` for Linux. On macOS, install Xcode Command Line Tools (`clang++`) instead of `gxx_linux-64`.

## Running the Pipeline
```bash
chmod +x run.sh
./run.sh
```
The script runs 5 stages: data generation, validation, C++ cashflow engine, liquidity reporting, and stress testing. Outputs are written to `data/processed/`.

## Running the API & UI
```bash
uvicorn api.main:app --reload
```
Open `http://127.0.0.1:8000/ui` in a browser.

## Running Tests
```bash
pytest tests/
```

## Future Improvements
- Replace CSV outputs for engine bridging with direct PyArrow bindings.
- Implement full date arithmetic instead of simplified `period_N` assumptions.
- Apply `interest_rate_shock` with a documented regulatory formula and expand test coverage for the C++ engine and API endpoints.
