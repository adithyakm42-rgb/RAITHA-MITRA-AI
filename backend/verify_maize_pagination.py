from app.integrations.data_gov_client import DataGovClient

client = DataGovClient()

for offset in range(0, 200, 50):
    response = client.fetch_records(
        state="Karnataka",
        district="",
        commodity="",
        limit=50,
        offset=offset,
    )

    maize = [
        r for r in response.records
        if "maize" in (r.commodity or "").lower()
    ]

    print(f"\nOffset {offset}")
    print("Records fetched:", len(response.records))
    print("Maize records:", len(maize))

    for r in maize:
        print(
            r.district, "|",
            r.market, "|",
            r.arrival_date, "|",
            r.modal_price
        )
