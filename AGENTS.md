# Financial Risk Analytics Platform: guide for AI agents

Shared rules: [kadeep47/agents-workflow](https://github.com/kadeep47/agents-workflow) `AGENTS.md` (a private rule book; if you can't open it, the rules below are enough to work here). This file adds what is specific to this repo and wins on conflicts.

## What this is
A Basel III / ALM analytics pipeline: it generates synthetic, schema-validated balance-sheet data, schedules and amortises cashflows in a multi-threaded C++17 engine, computes liquidity metrics (LCR and NSFR proxies) in Python, and runs stress scenarios on deposit run-offs and default rates. All data is synthetic.

## Layout
- `data_platform/`: synthetic data generator and validator.
- `cashflow_engine/`: C++17 engine (`src/`, `CMakeLists.txt`) and its Python runner.
- `reporting_engine/`: liquidity metrics.
- `stress_testing/`: scenario models and runner.
- `api/`, `frontend/`: FastAPI entry point and a static dashboard.
- `shared/`: configs, schemas, utilities. `tests/`: pytest.

## Commands
- Install: `conda env create -f environment.yml && conda activate financial_risk`
- Test: `pytest tests/`
- Run the pipeline: `./run.sh`

## Repo rules
1. Test first; run `pytest tests/` before saying done. Regulatory formulas get a test with a hand-checked example.
2. Public repo: anyone can read it. Never commit secrets, `.env` files, personal data or employer code, and open a PR for every change; the owner reviews and merges.
3. Data stays synthetic. Never add real bank, client or employer data, and never copy code from an employer's systems.
4. Cite the Basel / regulatory source for any rule or haircut you add.
5. Branch per change named `<type>/<YYYY-MM-DD>_main/<short-description>`, PR into `main`.

## TODO

`TODO.md` tracks this repo's feature and implementation work. Check it before starting work, and keep it current: every entry says why it is needed, when it is needed, and its timeline.
