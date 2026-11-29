from app.integrations.data_gov_client import DataGovClient

client = DataGovClient()

for district in ["Shimoga", "Shivamogga", "Shimooga"]:
    response = client.fetch_records(
        state="Karnataka",
        district=district,
        commodity="Maize",
        limit=100,
        offset=0,
    )

    print(f"\nDISTRICT TEST: {district}")
    print("Records:", len(response.records))
    print("Total:", response.total)
