import json
import math
import os
import subprocess
import sys

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(ROOT_DIR)
from shared.utils.io import load_dataframe

app = FastAPI()

# Mount frontend
frontend_dir = os.path.join(ROOT_DIR, "frontend")
os.makedirs(frontend_dir, exist_ok=True)
app.mount("/ui", StaticFiles(directory=frontend_dir, html=True), name="ui")


class StageResponse(BaseModel):
    status: str
    message: str


def run_script(script_path: str) -> dict:
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            cwd=ROOT_DIR,
            text=True,
            capture_output=True,
            check=True,
        )
        return {"status": "success", "message": result.stdout}
    except subprocess.CalledProcessError as e:
        return {"status": "error", "message": e.stderr + "\n" + e.stdout}


def _execute_stage(script_path: str) -> dict:
    res = run_script(script_path)
    if res["status"] == "error":
        raise HTTPException(status_code=500, detail=res["message"])
    return res


@app.post("/api/run/data-generation", response_model=StageResponse)
def run_data_gen():
    return _execute_stage("data_platform/generator.py")


@app.post("/api/run/data-validation", response_model=StageResponse)
def run_data_val():
    return _execute_stage("data_platform/validator.py")


@app.post("/api/run/cashflow", response_model=StageResponse)
def run_cashflow():
    return _execute_stage("cashflow_engine/runner.py")


@app.post("/api/run/reporting", response_model=StageResponse)
def run_reporting():
    return _execute_stage("reporting_engine/liquidity_metrics.py")


@app.post("/api/run/stress-testing", response_model=StageResponse)
def run_stress():
    return _execute_stage("stress_testing/scenario_runner.py")


@app.get("/api/data/raw-instruments")
def get_raw_instruments():
    try:
        df = load_dataframe(os.path.join(ROOT_DIR, "data/raw/raw_instruments.csv"), format="csv")
        return {"data": df.head(50).to_dict(orient="records"), "total": len(df)}
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/data/clean-instruments")
def get_clean_instruments():
    try:
        df = load_dataframe(os.path.join(ROOT_DIR, "data/processed/clean_instruments.parquet"), format="parquet")
        return {"data": df.head(50).to_dict(orient="records"), "total": len(df)}
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/data/cashflows")
def get_cashflows():
    try:
        df = load_dataframe(os.path.join(ROOT_DIR, "data/processed/cashflows.parquet"), format="parquet")
        return {"data": df.head(50).to_dict(orient="records"), "total": len(df)}
    except Exception as e:
        return {"error": str(e)}


def _sanitize_records(records: list[dict]) -> list[dict]:
    """Replace non-finite float values (inf, nan) with None for strict JSON responses."""
    return [
        {
            k: (None if isinstance(v, float) and not math.isfinite(v) else v)
            for k, v in row.items()
        }
        for row in records
    ]


@app.get("/api/data/reports")
def get_reports():
    try:
        lcr = _sanitize_records(
            load_dataframe(os.path.join(ROOT_DIR, "data/processed/liquidity_report.csv"), format="csv").to_dict(orient="records")
        )
        nsfr = _sanitize_records(
            load_dataframe(os.path.join(ROOT_DIR, "data/processed/nsfr_report.csv"), format="csv").to_dict(orient="records")
        )
        return {"lcr": lcr, "nsfr": nsfr}
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/data/stress-results")
def get_stress_results():
    try:
        with open(os.path.join(ROOT_DIR, "data/processed/stress_results.json"), "r") as f:
            return json.load(f)
    except Exception as e:
        return {"error": str(e)}
