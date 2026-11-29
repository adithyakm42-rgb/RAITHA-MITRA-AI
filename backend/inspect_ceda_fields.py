from datetime import date
from app.integrations.ceda_client import CEDAClient

response = CEDAClient().fetch_prices(
    commodity_id=4,
    state_id=29,
    district_ids=[568],
    from_date=date(2024, 1, 1),
    to_date=date(2025, 12, 31),
    indicator="price",
)

records = response.get("output", {}).get("data", [])

if records:
    print("FIELDS:")
    print(list(records[0].keys()))

    print("\nSAMPLE RECORD:")
    print(records[0])
else:
    print("No records returned.")
