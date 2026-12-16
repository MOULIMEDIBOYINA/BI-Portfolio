
import duckdb


database_path = "D:/My projects/BI-Portfolio/Python/data/DataWarehouse.db"
con = duckdb.connect(str(database_path))

print(con.execute("""
    SELECT *
    FROM bronze.insurance_data
    LIMIT 10
""").df())

print(con.execute("""
    SELECT *
    FROM silver.stg_insurance_data
    LIMIT 10
""").df())

print(con.execute("""
    SELECT *
    FROM silver.insurance_data
    LIMIT 10
""").df())

print(con.execute("""
    SELECT *
    FROM gold.policy_data
    LIMIT 10
""").df())

print(con.execute("""
    SELECT *
    FROM gold.claim_data
    LIMIT 10
""").df())

queries = {
    "Bronze": "SELECT COUNT(*) FROM bronze.insurance_data",
    "Silver Staging": "SELECT COUNT(*) FROM silver.stg_insurance_data",
    "Silver Target": "SELECT COUNT(*) FROM silver.insurance_data",
    "Gold Policy": "SELECT COUNT(*) FROM gold.policy_data",
    "Gold Claims": "SELECT COUNT(*) FROM gold.claim_data"
}

for layer, query in queries.items():

    count = con.execute(query).fetchone()[0]

    print(f"{layer}: {count} records")