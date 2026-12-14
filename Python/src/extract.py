from pathlib import Path
import pandas as pd

def extract_data():

    file_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "raw"
        / "insurance_policies_claims_2018_2025.csv"
    )

    df = pd.read_csv(file_path)

    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    return df


if __name__ == "__main__":
    extract_data()