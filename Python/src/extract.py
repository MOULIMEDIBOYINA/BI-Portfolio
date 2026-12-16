from pathlib import Path
import pandas as pd

def extract_data(file_path: Path) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    return df
