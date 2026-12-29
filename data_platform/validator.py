import os
import sys
from datetime import date

import pandas as pd
from pydantic import ValidationError

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.schemas.instrument import Instrument
from shared.utils.io import load_dataframe, save_dataframe


def _coerce_date(value):
    if isinstance(value, pd.Timestamp):
        return value.date()
    if isinstance(value, str):
        return pd.to_datetime(value).date()
    if isinstance(value, date):
        return value
    return value


def validate_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validates a pandas DataFrame against the Instrument Pydantic schema.
    Returns a cleaned DataFrame containing only valid records.
    """
    valid_records = []
    errors = 0

    for idx, row in df.iterrows():
        try:
            data_dict = row.to_dict()
            data_dict['start_date'] = _coerce_date(data_dict['start_date'])
            data_dict['maturity_date'] = _coerce_date(data_dict['maturity_date'])

            validated = Instrument(**data_dict)
            valid_records.append(validated.model_dump())
        except (ValidationError, ValueError, TypeError) as e:
            errors += 1
            print(f"Validation error at row {idx}: {e}")

    print(f"Validation complete: {len(valid_records)} valid, {errors} errors.")
    return pd.DataFrame(valid_records)


if __name__ == "__main__":
    df = load_dataframe("data/raw/raw_instruments.csv", format="csv")
    cleaned_df = validate_dataset(df)
    save_dataframe(cleaned_df, "data/processed/clean_instruments.parquet", format="parquet")
