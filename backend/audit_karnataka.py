import duckdb

file = "data/historical/karnataka_all_years.parquet"
con = duckdb.connect()

print("\n===== DATA QUALITY AUDIT =====")

print("\n1. YEARLY RECORD COVERAGE")
print(con.execute("""
    SELECT YEAR(Arrival_Date) AS year, COUNT(*) AS records
    FROM read_parquet(?)
    GROUP BY year
    ORDER BY year
""", [file]).fetchdf().to_string(index=False))

print("\n2. INVALID PRICE RECORDS")
print(con.execute("""
    SELECT
        COUNT(*) FILTER (WHERE Modal_Price IS NULL) AS missing_modal,
        COUNT(*) FILTER (WHERE Modal_Price <= 0) AS non_positive_modal,
        COUNT(*) FILTER (WHERE Min_Price IS NULL) AS missing_min,
        COUNT(*) FILTER (WHERE Max_Price IS NULL) AS missing_max,
        COUNT(*) FILTER (WHERE Min_Price > Max_Price) AS invalid_bounds
    FROM read_parquet(?)
""", [file]).fetchdf().to_string(index=False))

print("\n3. DUPLICATE MARKET-COMMODITY-DATE RECORDS")
print(con.execute("""
    SELECT COUNT(*) AS duplicate_groups
    FROM (
        SELECT State, District, Market, Commodity, Variety, Arrival_Date
        FROM read_parquet(?)
        GROUP BY State, District, Market, Commodity, Variety, Arrival_Date
        HAVING COUNT(*) > 1
    )
""", [file]).fetchdf().to_string(index=False))

print("\n4. TOP 20 COMMODITIES")
print(con.execute("""
    SELECT Commodity, COUNT(*) AS records
    FROM read_parquet(?)
    GROUP BY Commodity
    ORDER BY records DESC
    LIMIT 20
""", [file]).fetchdf().to_string(index=False))

print("\n5. TOP 20 MARKETS")
print(con.execute("""
    SELECT Market, District, COUNT(*) AS records
    FROM read_parquet(?)
    GROUP BY Market, District
    ORDER BY records DESC
    LIMIT 20
""", [file]).fetchdf().to_string(index=False))

print("\n6. DATASET AUDIT COMPLETED")
