import duckdb
from pathlib import Path

def create_schemas(con):
    con.execute("""CREATE SCHEMA IF NOT EXISTS bronze""")
    con.execute("""CREATE SCHEMA IF NOT EXISTS silver""")
    con.execute("""CREATE SCHEMA IF NOT EXISTS gold""")

def load_bronze(con, df):
    con.register("source_data", df)
    con.execute("""CREATE OR REPLACE TABLE bronze.insurance_data AS SELECT * FROM source_data""")

def load_silver(con):
    con.execute("""
    CREATE OR REPLACE TABLE silver.insurance_data AS SELECT * FROM bronze.insurance_data
    where FALSE""")
    # Get all column names dynamically from Bronze
    columns = [row[0]
    for row in con.execute("""
        DESCRIBE bronze.insurance_data
    """).fetchall()]

    update_columns = [
    col for col in columns
    if col != "policy_id"]

    update_clause = ", ".join(
    f'"{col}" = source."{col}"'
    for col in update_columns)

    insert_columns = ", ".join(
    f'"{col}"'
    for col in columns
    )

    insert_values = ", ".join(
    f'source."{col}"'
    for col in columns)

    merge_sql = f""" MERGE INTO silver.insurance_data AS target

    USING bronze.insurance_data AS source

    ON target.policy_id = source.policy_id

    WHEN MATCHED THEN
        UPDATE SET {update_clause}

    WHEN NOT MATCHED THEN
        INSERT ({insert_columns})
        VALUES ({insert_values})
    """

    con.execute(merge_sql)

def load_gold(con):

    con.execute("""
    CREATE ViEW IF NOT EXISTS gold.policy_data AS
    SELECT policy_id,
        policy_number,
        customer_id,
        policy_start_date,
        policy_end_date,
        renewal_date,
        policy_status,
        insurance_type,
        payment_frequency,
        premium_amount_eur,
        deductible_eur,
        coverage_limit_eur,
        total_paid_eur,
        outstanding_balance_eur
    FROM silver.insurance_data
    """)

    con.execute("""
    CREATE VIEW IF NOT EXISTS gold.claim_data AS
    SELECT claim_id,
        claim_date,
        claim_status,
        claim_amount_eur,
        claim_approved_amount_eur,
        claim_description
    FROM silver.insurance_data
    """)


        

def load_data(df,path):
    database_path = path/"data"/"DataWarehouse.db"
    database_path.parent.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    con = duckdb.connect(str(database_path))
    create_schemas(con)
    load_bronze(con, df)
    load_silver(con)
    load_gold(con)

    con.close

