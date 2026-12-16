
import duckdb


# --------------------------------------------------
# 1. CREATE SCHEMAS
# --------------------------------------------------

def create_schemas(con):

    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    con.execute("CREATE SCHEMA IF NOT EXISTS silver")
    con.execute("CREATE SCHEMA IF NOT EXISTS gold")


def load_bronze(con, df):

    con.register("source_data", df)

    try:

        # Create Bronze table only if it does not exist
        con.execute("""
            CREATE TABLE IF NOT EXISTS bronze.insurance_data
            AS
            SELECT * FROM source_data
            WHERE FALSE
        """)

        # Append raw data into Bronze
        con.execute("""
            INSERT INTO bronze.insurance_data
            SELECT * FROM source_data
        """)

        bronze_df = con.execute("""
            SELECT *
            FROM bronze.insurance_data
        """).df()
        return bronze_df
        

    finally:
        con.unregister("source_data")
        
       


def load_silver(con, df):

    con.register("transformed_data", df)

    try:

        con.execute("""
            CREATE TABLE IF NOT EXISTS silver.stg_insurance_data
            AS
            SELECT * FROM transformed_data
            WHERE FALSE
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS silver.insurance_data
            AS
            SELECT * FROM transformed_data
            WHERE FALSE
        """)

        columns = [
            row[0]
            for row in con.execute("""
                DESCRIBE silver.stg_insurance_data
            """).fetchall()
        ]

        # Define business key
        primary_key = "policy_id"

        if primary_key not in columns:
            raise ValueError(
                f"{primary_key} column not found in Silver Staging"
            )

        update_columns = [
            col for col in columns
            if col != primary_key
        ]

        update_clause = ", ".join(
            f'"{col}" = source."{col}"'
            for col in update_columns
        )

        # Dynamic INSERT columns
        insert_columns = ", ".join(
            f'"{col}"'
            for col in columns
        )

        # Dynamic INSERT values
        insert_values = ", ".join(
            f'source."{col}"'
            for col in columns
        )

        # Begin transaction
        con.execute("BEGIN TRANSACTION")

        try:

            # --------------------------------------
            # STEP 1: TRUNCATE SILVER STAGING
            # --------------------------------------

            con.execute("""
                TRUNCATE TABLE silver.stg_insurance_data
            """)

            # --------------------------------------
            # STEP 2: LOAD TRANSFORMED DATA
            # --------------------------------------

            con.execute("""
                INSERT INTO silver.stg_insurance_data
                SELECT * FROM transformed_data
            """)

            # --------------------------------------
            # STEP 3: INCREMENTAL MERGE
            # --------------------------------------

            if update_columns:

                merge_sql = f"""
                    MERGE INTO silver.insurance_data AS target

                    USING silver.stg_insurance_data AS source

                    ON target."{primary_key}" =
                       source."{primary_key}"

                    WHEN MATCHED THEN
                        UPDATE SET {update_clause}

                    WHEN NOT MATCHED THEN
                        INSERT ({insert_columns})
                        VALUES ({insert_values})
                """

            else:

                merge_sql = f"""
                    MERGE INTO silver.insurance_data AS target

                    USING silver.stg_insurance_data AS source

                    ON target."{primary_key}" =
                       source."{primary_key}"

                    WHEN NOT MATCHED THEN
                        INSERT ({insert_columns})
                        VALUES ({insert_values})
                """

            con.execute(merge_sql)

            # Commit transaction
            con.execute("COMMIT")


        except Exception:

            con.execute("ROLLBACK")
            raise

    finally:

        con.unregister("transformed_data")


# --------------------------------------------------
# 4. GOLD - BUSINESS VIEWS
# --------------------------------------------------

def load_gold(con):

    # Policy Analytics View
    con.execute("""
        CREATE OR REPLACE VIEW gold.policy_data AS

        SELECT
            policy_id,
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

    # Claims Analytics View
    con.execute("""
        CREATE OR REPLACE VIEW gold.claim_data AS

        SELECT
            claim_id,
            claim_date,
            claim_status,
            claim_amount_eur,
            claim_approved_amount_eur,
            claim_description

        FROM silver.insurance_data
    """)

