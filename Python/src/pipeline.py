import pandas as pd
from pathlib import Path
from extract import extract_data
from validate import validate_data
from transform import transform_data
from load import load_data

if __name__ == "__main__":
    root=Path(__file__).parent.parent
    print(root)
    file_path = root /"data"/"raw"/"insurance_policies_claims_2018_2025.csv"
    raw_df = extract_data(file_path)
    valid_df, rejected_df = validate_data(raw_df)
    transformed_df = transform_data(valid_df)
    load_data(transformed_df,root)