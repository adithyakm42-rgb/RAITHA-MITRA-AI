import duckdb
from huggingface_hub import hf_hub_download
from pathlib import Path

source = hf_hub_download(
    repo_id="DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026",
    repo_type="dataset",
    filename="data/mandi_daily_by_year/mandi_daily_2025.parquet",
)

output_dir = Path("data/historical")
output_dir.mkdir(parents=True, exist_ok=True)
output = str(output_dir / "karnataka_2025.parquet")

con = duckdb.connect()

con.execute("""
    COPY (
        SELECT *
        FROM read_parquet(?)
        WHERE lower(trim(State)) = 'karnataka'
    )
    TO ?
    (FORMAT PARQUET)
""", [source, output])

stats = con.execute("""
    SELECT
        COUNT(*),
        MIN(Arrival_Date),
        MAX(Arrival_Date),
        COUNT(DISTINCT Commodity),
        COUNT(DISTINCT Market)
    FROM read_parquet(?)
""", [output]).fetchone()

print("\nKARNATAKA 2025 EXTRACTION COMPLETE")
print("Records:", stats[0])
print("First date:", stats[1])
print("Last date:", stats[2])
print("Commodities:", stats[3])
print("Markets:", stats[4])
print("Output:", output)
