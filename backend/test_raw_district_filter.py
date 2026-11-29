import httpx
from app.integrations.data_gov_client import DataGovClient

client = DataGovClient()

params = {
    "api-key": client.api_key,
    "format": "json",
    "limit": 100,
    "offset": 0,
    "filters[district]": "Shimoga",
}

with httpx.Client(timeout=client.timeout, trust_env=False) as http:
    response = http.get(
        client.endpoint_url,
        params=params,
        headers=client.headers,
    )

print("HTTP STATUS:", response.status_code)

data = response.json()

print("TOTAL:", data.get("total"))
print("RECORDS:", len(data.get("records", [])))

for r in data.get("records", []):
    print(
        r.get("state"), "|",
        r.get("district"), "|",
        r.get("market"), "|",
        r.get("commodity"), "|",
        r.get("arrival_date"), "|",
        r.get("modal_price")
    )
