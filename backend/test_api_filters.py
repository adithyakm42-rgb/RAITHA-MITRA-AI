import httpx
from app.integrations.data_gov_client import DataGovClient

client = DataGovClient()

tests = [
    ("Karnataka only", {"filters[state]": "Karnataka"}),
    ("Maize only", {"filters[commodity]": "Maize"}),
    ("Karnataka + Maize", {
        "filters[state]": "Karnataka",
        "filters[commodity]": "Maize",
    }),
    ("No filters", {}),
]

for name, filters in tests:
    params = {
        "api-key": client.api_key,
        "format": "json",
        "limit": 10,
        "offset": 0,
    }
    params.update(filters)

    with httpx.Client(
        timeout=client.timeout,
        trust_env=False,
    ) as http:
        response = http.get(
            client.endpoint_url,
            params=params,
            headers=client.headers,
        )

    data = response.json()

    print("\n" + "=" * 50)
    print(name)
    print("HTTP:", response.status_code)
    print("Total:", data.get("total"))
    print("Records:", len(data.get("records", [])))

    for r in data.get("records", [])[:3]:
        print(
            r.get("state"), "|",
            r.get("district"), "|",
            r.get("market"), "|",
            r.get("commodity")
        )
