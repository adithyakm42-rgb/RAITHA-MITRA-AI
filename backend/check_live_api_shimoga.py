from app.integrations.data_gov_client import DataGovClient

client = DataGovClient()

response = client.fetch_records(
    state="Karnataka",
    district="Shivamogga",
    commodity="Maize",
    limit=100,
    offset=0,
)

print("\nDATA.GOV.IN SHIVAMOGGA MAIZE AUDIT")
print("=" * 60)
print("Records returned:", len(response.records))
print("Total available:", response.total)

for r in response.records:
    print(
        r.state, "|",
        r.district, "|",
        r.market, "|",
        r.commodity, "|",
        r.arrival_date, "|",
        r.modal_price
    )
