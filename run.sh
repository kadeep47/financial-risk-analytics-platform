#!/usr/bin/env bash
set -euo pipefail

if command -v python >/dev/null 2>&1; then
  PYTHON="python"
else
  PYTHON="python3"
fi

echo "Starting Financial Risk Analytics Platform Pipeline..."

# 1. Generate Raw Data
echo "[1/5] Generating raw data..."
"$PYTHON" data_platform/generator.py

# 2. Extract, Transform, Validate
echo "[2/5] Validating and cleaning data..."
"$PYTHON" data_platform/validator.py

# 3. Cashflow Calculation (C++ Engine wrapped in Python runner)
echo "[3/5] Running C++ Cashflow Engine..."
"$PYTHON" cashflow_engine/runner.py

# 4. Generate Liquidity metrics
echo "[4/5] Calculating Liquidity Metrics..."
"$PYTHON" reporting_engine/liquidity_metrics.py

# 5. Stress Testing
echo "[5/5] Running Scenario Stress Tests..."
"$PYTHON" stress_testing/scenario_runner.py

echo "Pipeline complete! Outputs are located in data/processed/"
