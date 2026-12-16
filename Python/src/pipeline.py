
from pathlib import Path
import duckdb

from extract import extract_data
from validate import validate_data
from transform import transform_data
from load import (
    create_schemas,
    load_bronze,
    load_silver,
    load_gold
)


if __name__ == "__main__":

    root = Path(__file__).parent.parent

    file_path = (
        root / "data" / "raw" /"insurance_policies_claims_clean_15.csv"
    )

    database_path = root / "data" / "DataWarehouse.db"

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # 2. Extract source data
    raw_df = extract_data(file_path)

    # 3. Connect to DuckDB
    con = duckdb.connect(str(database_path))

    try:

        create_schemas(con)
        load_bronze(con, raw_df)
        valid_df, rejected_df = validate_data(raw_df)
        transformed_df = transform_data(valid_df)
        load_silver(con, transformed_df)
        load_gold(con)

        print("ETL Pipeline executed successfully!")

    finally:
        con.close()
