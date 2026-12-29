# Codebase cleanup, tech-debt removal, and optimisation

- **Date:** 2026-12-29
- **Tool and model:** Antigravity, Gemini Helium (Medium)
- **Branch / PR:** `chore/2026-12-28_main/codebase-cleanup-tech-debt` (PR #2)

## Prompts
1. > Execute the staged codebase cleanup, tech-debt removal, and optimisation MR for the PUBLIC repo `kadeep47/financial-risk-analytics-platform` (PR #2): read workflow rules and repo docs, perform an end-to-end cleanup pass per `TODO.md` (dead code, duplication, docs/config alignment, safe optimisations, lint/test/build fixes, public-repo safety), update `TODO.md`, `CHANGELOG.md`, `docs/prompts/`, and `docs/decisions.md`, commit with conventional commits, verify locally, and push the branch without merging. [redacted: internal local paths and account note]

## Approach
1. Read `AGENTS.md`, `CLAUDE.md`, `README.md`, `TODO.md`, and every source file in the repository (Python, C++17, HTML/CSS/JS, shell, config).
2. Set up an isolated scratch Python 3.12 virtualenv with `uv` (did not pollute repo) and ran baseline `pytest tests/` and `g++ -std=c++17 -Wall -Wextra -Wpedantic`. Caught immediately that `pytest tests/` failed with `ModuleNotFoundError` because `pyproject.toml` was missing.
3. Wrote `tests/test_risk_engine.py` first (test-first) covering date coercion/validation errors, hand-checked LCR/NSFR formulas, non-mutating stress shocks, strict JSON float serialization, and FastAPI record sanitization.
4. Fixed bugs, removed unused imports/duplication, vectorized `calculate_nsfr()`, optimized C++ multithreading to use zero-copy index ranges and `reserve()`, cleaned up `frontend/app.js`, and aligned `run.sh`, `environment.yml`, `.gitignore`, and `README.md`.
5. Ran the full 5-stage pipeline end-to-end and tested FastAPI endpoints with `TestClient`. This caught a real HTTP 500 crash in `GET /api/data/reports` when `LCR Ratio` is `inf` (zero deposit outflows in `period_1`). Fixed it with `_sanitize_records()` and added a regression test.
6. Updated `TODO.md`, `CHANGELOG.md`, `docs/decisions.md`, and this prompt log.

## Outcome
- All cleanup items in `TODO.md` completed and verified.
- See `CHANGELOG.md` for the full list of additions, changes, fixes, and removals.
- See `docs/decisions.md` for the three recorded design decisions.
- Verification results:
  - `pytest tests/ -v`: 9 passed in 0.81s.
  - `g++ -std=c++17 -Wall -Wextra -Wpedantic -pthread`: 0 warnings; smoke test passed (0% loan EMI = `200`/`0`, malformed CSV row skipped).
  - Full 5-stage pipeline: 3,000 instruments generated and validated, 82,534 cashflows generated, LCR/NSFR reports and strict JSON `stress_results.json` created.
  - FastAPI `TestClient`: `GET /api/data/reports`, `GET /api/data/stress-results`, `GET /ui/` all returned HTTP 200 with valid strict JSON.
  - `bash -n run.sh` and `node --check frontend/app.js`: passed.

## Handoff
- **Done:** Cleanup pass, bug fixes, safe optimisations, unit tests, docs alignment, tracking files, local verification, and branch push.
- **Not done:** PR #2 is intentionally NOT merged (awaiting owner review). `interest_rate_shock` remains reserved/unapplied pending a cited regulatory formula.
- **Not verified:** `cmake`/`make` build path via `cashflow_engine/runner.py` was not invoked directly because `cmake` is not installed on this machine (C++ sources were compiled directly with `g++ -std=c++17 -Wall -Wextra -Wpedantic -pthread` instead). No Conda env test was run (`conda` is not installed).
- **Next step:** Owner reviews and merges PR #2 into `main`. Future feature iterations can replace CSV bridging with PyArrow bindings and implement full date arithmetic.
