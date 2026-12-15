
import duckdb


database_path = "D:/My projects/BI-Portfolio/Python/data/DataWarehouse.db"
con = duckdb.connect(str(database_path))

result=con.execute("""
SELECT count(*) FROM GOLD.policy_data
""")
print(result.fetchall())