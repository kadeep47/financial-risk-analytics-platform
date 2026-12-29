import os
import subprocess
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(ROOT_DIR)
from shared.utils.io import load_dataframe, save_dataframe


def run_engine():
    print("Preparing cashflow engine inputs...")
    clean_parquet = os.path.join(ROOT_DIR, "data/processed/clean_instruments.parquet")
    raw_csv = os.path.join(ROOT_DIR, "data/raw/raw_instruments.csv")
    clean_csv = os.path.join(ROOT_DIR, "data/processed/clean_instruments.csv")
    cashflows_csv = os.path.join(ROOT_DIR, "data/processed/cashflows.csv")
    cashflows_parquet = os.path.join(ROOT_DIR, "data/processed/cashflows.parquet")

    try:
        df = load_dataframe(clean_parquet, format="parquet")
    except Exception:
        df = load_dataframe(raw_csv, format="csv")

    save_dataframe(df, clean_csv, format="csv")

    build_dir = os.path.join(ROOT_DIR, "cashflow_engine/build")
    os.makedirs(build_dir, exist_ok=True)

    executable = os.path.join(build_dir, "engine")
    if not os.path.exists(executable):
        print("Compiling C++ Cashflow Engine...")
        subprocess.run(["cmake", ".."], cwd=build_dir, check=True)
        subprocess.run(["make"], cwd=build_dir, check=True)

    print("Running C++ Engine...")
    subprocess.run([executable, clean_csv, cashflows_csv], check=True)

    print("Converting outputs back to Parquet...")
    flows_df = load_dataframe(cashflows_csv, format="csv")
    save_dataframe(flows_df, cashflows_parquet, format="parquet")
    print("Engine execution complete!")


if __name__ == "__main__":
    run_engine()
