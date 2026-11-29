import duckdb

file = "data/historical/karnataka_all_years.parquet"
con = duckdb.connect()

print("\n===== DUPLICATE ANALYSIS =====")

print("\n1. DUPLICATE GROUP DISTRIBUTION")
print(con.execute("""
    SELECT duplicate_count, COUNT(*) AS groups
    FROM (
        SELECT
            State, District, Market, Commodity, Variety, Arrival_Date,
            COUNT(*) AS duplicate_count
        FROM read_parquet(?)
        GROUP BY State, District, Market, Commodity, Variety, Arrival_Date
        HAVING COUNT(*) > 1
    )
    GROUP BY duplicate_count
    ORDER BY duplicate_count
""", [file]).fetchdf().to_string(index=False))

print("\n2. DUPLICATES WITH DIFFERENT MODAL PRICES")
print(con.execute("""
    SELECT COUNT(*) AS conflicting_groups
    FROM (
        SELECT
            State, District, Market, Commodity, Variety, Arrival_Date,
            COUNT(DISTINCT Modal_Price) AS different_prices
        FROM read_parquet(?)
        GROUP BY State, District, Market, Commodity, Variety, Arrival_Date
        HAVING COUNT(*) > 1 AND COUNT(DISTINCT Modal_Price) > 1
    )
""", [file]).fetchdf().to_string(index=False))

print("\n3. SAMPLE DUPLICATE RECORDS")
print(con.execute("""
    SELECT State, District, Market, Commodity, Variety,
           Arrival_Date, Min_Price, Max_Price, Modal_Price, Grade
    FROM read_parquet(?)
    QUALIFY COUNT(*) OVER (
        PARTITION BY State, District, Market, Commodity, Variety, Arrival_Date
    ) > 1
    ORDER BY Arrival_Date DESC
    LIMIT 20
""", [file]).fetchdf().to_string(index=False))

print("\n4. DUPLICATE ANALYSIS COMPLETE")
