# DATA_SOURCE_VALIDATION.md

**Project:** RAITHA MITRA AI
**Phase:** 0 (Data Spike)
**Resource ID:** `9ef84268-d588-465a-a308-a864a43d0070`
**Resource title:** Current Daily Price of Various Commodities from Various Markets (Mandi)
**Status:** INCOMPLETE. Live API testing has NOT been performed. Phase 1 must not start until the blockers in section 8 are resolved.

---

## 1. Summary

| Question | Result |
|---|---|
| Resource ID exists on data.gov.in | **Verified.** The official resource page loads under this title. |
| Resource has its own working API | **Blocked / contradicted.** The official page states: *"The API for this resource does not exist. Please click the 'Request API' button."* |
| Dataset is the AGMARKNET daily mandi price data | **Verified** from the official page: wholesale max, min and modal prices, daily, sourced from AGMARKNET. |
| Dataset date coverage | **Concern.** The page lists a coverage range of 23/05/2013 to 23/04/2025. Today is 28/11/2026. Either the metadata is stale or the dataset has stopped updating. This must be checked with a live request. |
| Filter by state, district, market, commodity, arrival date | **Not verified.** No official filter documentation was found for this resource. |
| Three-day history available | **Not verified.** Depends on the API supporting an arrival-date filter and on data continuity (see the concern above). |
| Pagination and rate limits | **Partially verified.** Generic data.gov.in pattern uses `offset` and `limit`. The hourly limit of 1,000 requests comes from the api.data.gov developer manual; whether it applies to this endpoint is **unverified**. |
| Live test performed | **No.** This environment has no outbound network access. Nothing in this report reflects a live API response. |

**Bottom line:** the dataset exists and is the right kind of data, but the official resource page says it has no API, and its coverage metadata ends in April 2025. These two findings can block the whole plan. Confirming them requires running the probe script with a real key.

---

## 2. Verification Method and Evidence

Sources consulted (all accessed during this spike):

| # | Source | What it established |
|---|---|---|
| S1 | https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi | Resource title, granularity (daily), AGMARKNET origin, coverage dates 23/05/2013 to 23/04/2025, and the statement that no API exists for this resource. Lists "Sourced Webservices/APIs: Variety-wise Daily Market Price". |
| S2 | data.gov.in search results for the resource ID | Confirms the ID maps to the title above. |
| S3 | api.data.gov developer manual (https://api.data.gov/docs/developer-manual) | Generic rate-limit policy: default 1,000 requests per hour per key; `X-RateLimit-Limit` and `X-RateLimit-Remaining` response headers; 429 on exceeded limits. Applies to api.data.gov-hosted APIs. |
| S4 | Third-party R/Python client documentation (econabhishek.github.io/datagovindia) | Shows the URL pattern `https://api.data.gov.in/resource/<id>?api-key=<KEY>&format=json&offset=0&limit=10&filters[field]=value`. Third-party, not an official specification. |
| S5 | Official help page referenced by S4: https://data.gov.in/help/how-use-datasets-apis | Referenced as the official guide for obtaining a key. **Not fetched in this spike; must be read before the next phase.** |

**Excluded evidence:** a sample API key found in a public forum post was deliberately **not** used. Keys shared publicly are not valid for this project and may be revoked or misused.

**What was not verified:** any live response, any field name from the live API, any filter behaviour, pagination maximum, or actual rate limits for this resource.

---

## 3. Obtaining an API Key

Exact steps (from the official guide referenced by S4; confirm on S5 before relying on it):

1. Open https://data.gov.in and click **Register** (or **Sign up**). Use an email address you can access. If the portal asks for organisation details, use your project or personal details as applicable.
2. Verify your email address via the link sent to you.
3. Log in, then open **My Account** (https://data.gov.in/user is the page referenced by the third-party client as the key-generation page).
4. Generate an API key. Copy it once and store it securely.
5. Set it as an environment variable on your machine. Do not put it in any file tracked by git:
   ```bash
   export DATA_GOV_IN_API_KEY='your-key-here'
   ```
   On Windows PowerShell: `$env:DATA_GOV_IN_API_KEY = 'your-key-here'`
6. Never place the key in React code, browser code, `.env` files committed to git, screenshots, or chat messages.

If the portal's key-generation page has changed, follow the current instructions on https://data.gov.in/help/how-use-datasets-apis. This report does not guarantee the exact menu labels.

---

## 4. Endpoint and Parameters (documented pattern, unverified for this resource)

Base URL pattern (from S4, consistent with the official OGD platform):

```
GET https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070
```

| Parameter | Purpose | Status |
|---|---|---|
| `api-key` | Authentication | Pattern verified by third-party clients. Required. |
| `format` | `json` for JSON output | Pattern verified by third-party clients. |
| `offset` | Pagination start index | Pattern verified. |
| `limit` | Records per page | Pattern verified. **Maximum value unknown.** |
| `filters[<field>]` | Equality filter on a field | Pattern verified. **Valid field names unknown for this resource.** Expected candidates: `state`, `district`, `market`, `commodity`, `variety`, `arrival_date`. Do not assume these until a live response confirms them. |

The probe script accepts any filter field name, so it can test candidates without code changes.

---

## 5. Filter and Field Verification Status

| Requirement | Expected field | Status | Evidence / Next action |
|---|---|---|---|
| State filter | `state` | UNVERIFIED | Run `--state Karnataka --state Maharashtra`. |
| District filter | `district` | UNVERIFIED | Run `--filter state=Karnataka --filter district=<name>`. |
| Market filter | `market` | UNVERIFIED | Run with a known market name from the first sample. |
| Commodity filter | `commodity` | UNVERIFIED | Run `--filter commodity=Onion`. |
| Arrival date filter | `arrival_date` | UNVERIFIED | Run with a date. **Date format unknown** (dd/mm/yyyy vs yyyy-mm-dd). Test both. |
| Response field names | state, district, market, commodity, variety, grade, arrival_date, min_price, max_price, modal_price | PARTIALLY VERIFIED | The field list appears in a third-party resource description. Must be confirmed from the real response. |
| Price unit | Expected Rs/Quintal | UNVERIFIED | Must be confirmed from the response or the official metadata. |

---

## 6. Three-Day History Feasibility

Three-day history requires three things:

1. **An arrival-date filter** (or equivalent) in the API. UNVERIFIED.
2. **Continuous recent data.** The official page says coverage ends 23/04/2025. If that is accurate, **no records exist for the last 19 months**, and the three-day history feature cannot work with this resource at all.
3. **Reporting consistency.** Mandis do not report every day. Missing days must be shown as "No reported data", never filled.

**Current assessment:** feasibility is **unknown and at serious risk**. Items 1 and 2 must be checked before Phase 2.

---

## 7. Rate Limits and Pagination

| Item | Status |
|---|---|
| Default hourly limit: 1,000 requests per key | Documented for api.data.gov services (S3). **Unverified for this endpoint.** |
| Limit header names | `X-RateLimit-Limit` and `X-RateLimit-Remaining` per S3. Probe script records these. |
| 429 behaviour | Documented per S3. Probe script backs off on 429. |
| Maximum `limit` per page | **Unknown.** Third-party code uses values up to 10,000. Not verified. |
| Total record count | Not known until a live request. The script records any `total` field. |

**Ingestion design implication:** do not assume 10,000-record pages. Start with the probe's default of 10 records, then measure the real maximum before designing the scheduler.

---

## 8. Blockers Before Phase 1

| # | Blocker | Owner | How to resolve |
|---|---|---|---|
| B1 | No live API key tested | You | Complete section 3, then run the probe. |
| B2 | Official page says "API for this resource does not exist" | Team | Run the probe. If it returns no records, click **Request API** on the resource page and check the sibling resource "Variety-wise Daily Market Price" (mentioned in S1), which may be the working API. Do not switch resources without a live check. |
| B3 | Coverage metadata ends 23/04/2025 | Team | Run the probe with a filter for recent dates. If the newest `arrival_date` is in April 2025, the resource is unsuitable for a live product. |
| B4 | Filter field names unknown | Team | Use the first probe's `fields in first record` output. |
| B5 | Rate limit for this endpoint unknown | Team | Read the response headers from the probe. |
| B6 | Official key-generation guide (S5) not read | Team | Read https://data.gov.in/help/how-use-datasets-apis. |

**Go/no-go gate:** proceed to Phase 1 only if B1 to B4 are resolved and the newest record is recent enough to support a three-day history. If the resource has no recent data, the team needs an alternative source (for example, the AGMARKNET portal's own data export or a Variety-wise resource with current coverage), and the architecture document must be revised.

---

## 9. How to Run the Probe

From the `phase0` folder:

```bash
pip install requests

export DATA_GOV_IN_API_KEY='your-key-here'

# Test 1: two states (uses guessed field name 'state')
python fetch_mandi_sample.py --state Karnataka --state Maharashtra --limit 10

# Test 2: confirm field names and check dates
python fetch_mandi_sample.py --filter state=Karnataka --limit 5

# Test 3: arrival-date filter (try both formats if the first returns nothing)
python fetch_mandi_sample.py --filter state=Karnataka --filter arrival_date=27/11/2026
python fetch_mandi_sample.py --filter state=Karnataka --filter arrival_date=2026-11-27
```

Raw responses are saved to `samples/` as JSON. The API key is never written to these files.

**Interpreting the first run:**
- HTTP 403: key missing or invalid. Recheck section 3.
- HTTP 429: rate limit reached. Wait an hour and inspect `X-RateLimit-Remaining`.
- HTTP 200 with zero records: filter field name or value may be wrong. Inspect `top-level keys` and any message in the saved file.
- HTTP 200 with records: record the exact field names, date format, newest `arrival_date`, and `total` value here.

---

## 10. Live Test Results

**Status: NOT EXECUTED.** The following must be completed by running the probe and pasting results here.

| Test | Date run (UTC) | HTTP status | Records returned | Newest arrival_date | Field names confirmed | Notes |
|---|---|---|---|---|---|---|
| Karnataka sample | pending | pending | pending | pending | pending | |
| Maharashtra sample | pending | pending | pending | pending | pending | |
| Commodity filter (Onion) | pending | pending | pending | pending | pending | |
| Arrival date filter | pending | pending | pending | pending | pending | Date format: pending |
| Pagination (offset/limit) | pending | pending | pending | n/a | n/a | Max limit: pending |
| Rate limit headers | pending | pending | n/a | n/a | n/a | Limit: pending |

---

## 11. Decisions Needed

1. Approve the probe run with your key, then return the `samples/` files and the completed section 10.
2. If the live API has no recent data, decide between a different data source or a documented scope reduction.
3. Confirm that you accept the 23/04/2025 coverage concern as a blocker until disproved.

---

## 12. Open Questions

- Does the official "Request API" button produce a working API for this resource, and how long does it take?
- Is the sibling resource "Variety-wise Daily Market Price" current and does it expose the needed filters?
- What is the official maximum page size and hourly limit for this resource?
- Are historical records retained, or does the portal keep only a rolling window?
