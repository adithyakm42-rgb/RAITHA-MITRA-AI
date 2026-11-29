import duckdb

source = "data/historical/karnataka_all_years.parquet"
output = "data/historical/karnataka_db_ready.parquet"

con = duckdb.connect()

print("Preparing database-compatible historical data...")

con.execute("""
    COPY (
        SELECT
            State AS state,
            District AS district,
            Market AS market,
            Commodity AS commodity,
            Arrival_Date AS observation_date,

            MIN(Min_Price) AS min_price,
            MAX(Max_Price) AS max_price,
            MEDIAN(Modal_Price) AS modal_price,

            COUNT(*) AS source_records,
            COUNT(DISTINCT Variety) AS varieties,
            COUNT(DISTINCT Grade) AS grades

        FROM read_parquet(?)

        WHERE Modal_Price IS NOT NULL
          AND Modal_Price > 0

        GROUP BY
            State,
            District,
            Market,
            Commodity,
            Arrival_Date

    )
    TO ?
    (FORMAT PARQUET, COMPRESSION ZSTD)
""", [source, output])

print("\nCLEANED DATA SUMMARY")

print(con.execute("""
    SELECT
        COUNT(*) AS rows,
        MIN(observation_date) AS first_date,
        MAX(observation_date) AS last_date,
        COUNT(DISTINCT commodity) AS commodities,
        COUNT(DISTINCT market) AS markets,
        SUM(source_records) AS source_rows,
        MAX(source_records) AS largest_group
    FROM read_parquet(?)
""", [output]).fetchdf().to_string(index=False))

print("\nOUTPUT:", output)
print("Preparation complete.")
