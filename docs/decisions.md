# Decision Log

Append-only, newest first. Never rewrite an old entry; add a new one that replaces it.

## 2026-12-29 — Serialize non-finite liquidity ratios as `null` in JSON outputs

- **Status:** changed
- **Context:** In the C++ MVP engine, deposits mature at `period_12`/`period_4`, so `period_1` has zero deposit outflows and `calculate_lcr()` legitimately returns `float('inf')`. Writing `Infinity` to `stress_results.json` produces non-standard JSON that breaks strict `JSON.parse()` in browsers, and returning `inf` from FastAPI's `GET /api/data/reports` raised `ValueError: Out of range float values are not JSON compliant: inf` (HTTP 500).
- **Options considered:**
  1. Cap or clamp `inf` to a magic number (e.g. `999.0` or `0.0`).
  2. Convert non-finite floats (`inf`, `nan`) to `null` at the JSON serialization boundary and render `null` as `N/A` in the UI, while keeping `float('inf')` inside Python/pandas calculations.
- **Decision:** Option 2. Added `_to_json_float()` in `stress_testing/scenario_runner.py` (with `json.dump(..., allow_nan=False)`) and `_sanitize_records()` in `api/main.py`.
- **Why:** Avoids inventing fake numeric ratios while guaranteeing strict RFC 8259 JSON across both files and API responses.
- **Revisit when:** Deposit cashflows and date arithmetic produce realistic 30-day deposit outflows.

## 2026-12-29 — Leave `interest_rate_shock` unapplied in stress testing cleanup

- **Status:** changed (documented as deferred)
- **Context:** `StressScenario` and `shared/configs/scenarios.json` include `interest_rate_shock`, but `apply_stress()` only applies `loan_default` and `deposit_runoff`.
- **Options considered:**
  1. Invent a simplified shock multiplier during cleanup.
  2. Remove the field from the schema and JSON config.
  3. Keep the field and document explicitly in code and `README.md` that it is reserved until a cited regulatory formula is added.
- **Decision:** Option 3.
- **Why:** Repo rules require citing a Basel / regulatory source for any rule or haircut added, and removing the field would be a breaking schema change outside the scope of a cleanup pass.
- **Revisit when:** Adding a documented interest rate risk in the banking book (IRRBB) / EVE or NII shock model.

## 2026-12-29 — Add `pyproject.toml` pytest configuration instead of modifying imports

- **Status:** added
- **Context:** Running `pytest tests/` as documented in `AGENTS.md` and `README.md` failed with `ModuleNotFoundError: No module named 'data_platform'`.
- **Options considered:**
  1. Require `python -m pytest tests/` in docs.
  2. Add `pyproject.toml` with `[tool.pytest.ini_options] pythonpath = ["."]`.
- **Decision:** Option 2.
- **Why:** Fixes the documented `pytest tests/` command cleanly with zero code changes to modules or tests.
- **Revisit when:** Turning the repository into an installable Python package.
