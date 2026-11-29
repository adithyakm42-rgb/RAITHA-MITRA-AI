from datetime import date
from collections import defaultdict
from app.integrations.ceda_client import CEDAClient

client = CEDAClient()

response = client.fetch_prices(
    commodity_id=4,
    state_id=29,
    district_ids=[568],
    from_date=date(2024, 1, 1),
    to_date=date(2025, 12, 31),
    indicator="price",
)

records = response.get("output", {}).get("data", [])

if not isinstance(records, list):
    print("Unexpected response structure.")
    print(type(records))
    print(response)
    raise SystemExit(1)

markets = defaultdict(list)

for item in records:
    if not isinstance(item, dict):
        continue

    market_id = item.get("market_id")
    market_name = item.get("market") or item.get("market_name")
    record_date = item.get("date")

    markets[(market_id, market_name)].append(record_date)

print("\nREAD-ONLY CEDA MARKET AUDIT")
print("=" * 60)
print("Total records:", len(records))
print("Unique markets:", len(markets))

for (market_id, market_name), dates in sorted(
    markets.items(), key=lambda x: str(x[0])
):
    valid_dates = sorted(d for d in dates if d)

    print(
        f"ID: {market_id} | Name: {market_name} | "
        f"Records: {len(dates)} | "
        f"Dates: {valid_dates[0] if valid_dates else 'N/A'} "
        f"to {valid_dates[-1] if valid_dates else 'N/A'}"
    )
