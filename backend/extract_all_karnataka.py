import duckdb
from huggingface_hub import hf_hub_download
from pathlib import Path

repo = "DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026"
output_dir = Path("data/historical")
output_dir.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()
files = []

for year in range(2001, 2027):
    filename = f"data/mandi_daily_by_year/mandi_daily_{year}.parquet"

    try:
        print(f"\nDownloading {year}...")
        path = hf_hub_download(
            repo_id=repo,
            repo_type="dataset",
            filename=filename,
        )
        files.append(path)
    except Exception as e:
        print(f"Skipped {year}: {e}")

if not files:
    raise RuntimeError("No yearly dataset files were downloaded.")

print("\nFiltering Karnataka across downloaded years...")

con.execute("""
    COPY (
        SELECT *
        FROM read_parquet(?, union_by_name=true)
        WHERE lower(trim(State)) = 'karnataka'
    )
    TO ?
    (FORMAT PARQUET, COMPRESSION ZSTD)
""", [files, str(output_dir / "karnataka_all_years.parquet")])

result = con.execute("""
    SELECT
        COUNT(*),
        MIN(Arrival_Date),
        MAX(Arrival_Date),
        COUNT(DISTINCT Commodity),
        COUNT(DISTINCT Market)
    FROM read_parquet(?)
""", [str(output_dir / "karnataka_all_years.parquet")]).fetchone()

print("\n" + "=" * 40)
print("KARNATAKA HISTORICAL DATA COMPLETE")
print("=" * 40)
print("Records:", result[0])
print("First date:", result[1])
print("Last date:", result[2])
print("Commodities:", result[3])
print("Markets:", result[4])
print("Output: data/historical/karnataka_all_years.parquet")
