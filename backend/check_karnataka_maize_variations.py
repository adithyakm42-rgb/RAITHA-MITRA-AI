from app.integrations.data_gov_client import DataGovClient

client = DataGovClient()

all_records = []

for offset in [0, 100]:
    response = client.fetch_records(
        state="Karnataka",
        district="",
        commodity="",
        limit=100,
        offset=offset,
    )
    all_records.extend(response.records)

print("Total fetched:", len(all_records))
print("\nMaize-related records:")

for r in all_records:
    if "maize" in (r.commodity or "").lower():
        print(
            r.district, "|",
            r.market, "|",
            r.commodity, "|",
            r.arrival_date, "|",
            r.modal_price
        )
