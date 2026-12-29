# TODO

## Basic information

This file tracks what this project still needs: features to build and
implementation work to do. Every entry, in either section, must say:

- **Why** — why this is needed at all.
- **When** — when it is needed (the trigger, milestone or date that makes it due).
- **Timeline** — the expected timeline to do it once it is due.

Add new entries under the right section, keep the checkboxes honest, and move
finished entries to the bottom with the date they were done. Record the work in
the commits and in `CHANGELOG.md` where this repo has one.

## Features

Feature work: new capabilities this project should gain. One entry per feature.

<!--
### <Feature name>

- [ ] <What to build, in one or two lines.>
  - **Why:** <why this feature is needed>
  - **When:** <when it is needed — trigger, milestone or date>
  - **Timeline:** <expected timeline once due>
-->

_No feature entries yet._

## Implementation

Implementation work: building, fixing, cleaning up and improving what exists.
One entry per piece of work, each with why, when and timeline as above.

_No open implementation entries._

## Completed

- [x] **Codebase cleanup, tech-debt removal and optimisation** (2026-12-29) —
  cleaned up the codebase end to end:
  - Fixed C++17 engine UB/bugs: `hardware_concurrency() == 0` division-by-zero
    guard, `r == 0` loan EMI `0/0` NaN guard, CRLF line handling, malformed row
    skipping, output file open check, and zero-copy range batching with
    `reserve()` pre-allocation.
  - Fixed Python/API bugs: added `pyproject.toml` so `pytest tests/` resolves
    repo imports; replaced non-finite `inf`/`nan` floats with `None` in both
    `stress_results.json` and `GET /api/data/reports` (previously caused a 500
    JSON compliance crash when `period_1` had zero deposit outflows); fixed
    invalid return annotation in `stress_testing/scenario_runner.py`; resolved
    `ROOT_DIR` and `sys.executable` in `api/main.py` and wired `StageResponse`;
    reused `shared.utils.io` across `generator.py` and `api/main.py`; extracted
    `_coerce_date()` in `validator.py`; vectorized `calculate_nsfr()`.
  - Removed unused imports (`List` in `validator.py`, `Dict`/`Any` in
    `models.py`, `np` in `scenario_runner.py`, `ValidationError`/`pytest` in
    `test_data_generation.py`, `<iostream>` in `cashflow_calculator.cpp`).
  - Cleaned up `frontend/app.js`: fixed typo, awaited `/api/run/reporting`
    instead of using a blind `setTimeout`, and replaced dynamic `innerHTML`
    with `textContent` + `formatMetric()`.
  - Aligned `run.sh` (`[1/5]`–`[5/5]`, `python`/`python3` fallback),
    `environment.yml` (`fastapi`, `uvicorn`, macOS compiler note), `.gitignore`
    (`.venv/`, `.pytest_cache/`), and `README.md`.
  - Added 7 unit tests in `tests/test_risk_engine.py` (all 9 tests pass).
  - Verified: `pytest tests/ -v` (9 passed), `g++ -std=c++17 -Wall -Wextra -Wpedantic`
    (0 warnings), C++ smoke test (0% loan + malformed row), full 5-stage
    pipeline (3,000 instruments → 82,534 cashflows), FastAPI `TestClient`
    checks on `/api/data/reports`, `/api/data/stress-results`, `/ui/`,
    `bash -n run.sh`, and `node --check frontend/app.js`.
  - **Why:** every idea here has gone through multiple iterations and changes
    without a dedicated cleanup pass, so debt and misalignment accumulate.
  - **When:** before the next feature iteration on this repo, or whenever an
    agent next picks this repo up — whichever comes first.
  - **Timeline:** one focused pass; completed in a single sitting.
