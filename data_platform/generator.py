import os
import sys
import uuid
from datetime import date, timedelta
from typing import Dict, List

import numpy as np
import pandas as pd

# Allow running this script directly from any working directory.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.schemas.instrument import Instrument
from shared.utils.io import save_dataframe

def generate_synthetic_data(num_records: int = 1000) -> pd.DataFrame:
    """
    Generate synthetic financial instrument data and validate using Pydantic schema.
    """
    records: List[Dict] = []

    types = ["loan", "bond", "deposit"]
    frequencies = ["monthly", "quarterly"]
    segments = ["retail", "corporate"]

    # Statistical parameters for interest rates and notionals
    # Notional: log-normal distribution
    mu, sigma = 10.0, 1.5

    for _ in range(num_records * len(types)):
        inst_type = str(np.random.choice(types))

        # Interest rate follows normal distribution (mean=5%, std=2%) clipped to positive
        rate = float(max(0.001, np.random.normal(loc=0.05, scale=0.02)))

        # Notional follows log-normal distribution
        notional = float(np.random.lognormal(mean=mu, sigma=sigma))

        # Start date between 1 year ago and today
        start_days_ago = int(np.random.randint(0, 365))
        start_d = date.today() - timedelta(days=start_days_ago)

        # Tenure uniform range: 1 to 30 years
        tenure_years = int(np.random.randint(1, 30))
        maturity_d = start_d + timedelta(days=tenure_years * 365)

        raw_dict = {
            "instrument_id": str(uuid.uuid4()),
            "instrument_type": inst_type,
            "notional": notional,
            "interest_rate": rate,
            "start_date": start_d,
            "maturity_date": maturity_d,
            "payment_frequency": str(np.random.choice(frequencies)),
            "customer_segment": str(np.random.choice(segments)),
        }

        # Validate data
        validated = Instrument(**raw_dict)
        records.append(validated.model_dump())

    return pd.DataFrame(records)

def main():
    print("Generating synthetic financial data...")
    df = generate_synthetic_data(num_records=1000)

    out_path = "data/raw/raw_instruments.csv"
    save_dataframe(df, out_path, format="csv")
    print(f"Successfully generated {len(df)} records to {out_path}.")

    try:
        save_dataframe(df, "data/raw/raw_instruments.parquet", format="parquet")
        print("Successfully generated parquet format as well.")
    except Exception as e:
        print(f"Skipping parquet export (requires pyarrow or fastparquet): {e}")

if __name__ == "__main__":
    main()
