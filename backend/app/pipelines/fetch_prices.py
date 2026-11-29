import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from app.integrations.data_gov_client import DataGovClient, RawGovernmentRecord
from app.core.exceptions import DataPipelineError

logger = logging.getLogger("raitha_mitra.fetch_prices")

# Standard comprehensive catalog of Indian States and Union Territories
ALL_INDIAN_STATES: List[str] = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
    "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
    "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"
]

# Phase 2 primary pilot focus states
DEFAULT_FOCUS_STATES: List[str] = ["Karnataka", "Maharashtra"]


class FetchResult(BaseModel):
    records: List[RawGovernmentRecord] = Field(default_factory=list)
    total_fetched: int = 0
    successful_states: List[str] = Field(default_factory=list)
    failed_states: Dict[str, str] = Field(default_factory=dict)
    fetch_timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    raw_debug_files: List[str] = Field(default_factory=list)


def save_raw_debug_payload(
    state: str,
    page: int,
    data: dict,
    debug_dir: str = "data/raw"
) -> Optional[str]:
    """
    Saves raw government JSON responses for debugging and audit without secrets.
    """
    try:
        os.makedirs(debug_dir, exist_ok=True)
        timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        sanitized_state = state.lower().replace(" ", "_")
        filename = f"{timestamp_str}_{sanitized_state}_p{page}.json"
        filepath = os.path.join(debug_dir, filename)

        # Sanitize data to guarantee no credentials leaked
        clean_data = dict(data)
        if "api-key" in clean_data:
            del clean_data["api-key"]

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(clean_data, f, ensure_ascii=False, indent=2)

        return filepath
    except Exception as e:
        logger.warning(f"Could not save raw debug file for {state}: {e}")
        return None


def fetch_state_market_prices(
    client: DataGovClient,
    state: str,
    commodity: Optional[str] = None,
    page_size: int = 100,
    max_pages: Optional[int] = None,
    store_debug_json: bool = False,
    debug_dir: str = "data/raw"
) -> List[RawGovernmentRecord]:
    """
    Paginates through all market records for a given state.
    """
    all_state_records: List[RawGovernmentRecord] = []
    offset = 0
    page = 1

    while True:
        logger.info(f"Fetching state={state} page={page} offset={offset} limit={page_size}")
        response = client.fetch_records(
            state=state,
            commodity=commodity,
            limit=page_size,
            offset=offset
        )

        if store_debug_json:
            save_raw_debug_payload(state, page, response.model_dump(), debug_dir)

        records_count = len(response.records)
        all_state_records.extend(response.records)

        # Termination conditions
        if records_count == 0 or records_count < page_size:
            break
        if offset + records_count >= response.total:
            break
        if max_pages and page >= max_pages:
            break

        offset += page_size
        page += 1

    logger.info(f"Completed fetching state={state}. Total records retrieved={len(all_state_records)}")
    return all_state_records


def fetch_configured_prices(
    client: Optional[DataGovClient] = None,
    states: Optional[List[str]] = None,
    commodity: Optional[str] = None,
    page_size: int = 100,
    max_pages_per_state: Optional[int] = None,
    store_debug_json: bool = False,
    debug_dir: str = "data/raw"
) -> FetchResult:
    """
    Fetches agricultural price records across configured Indian states.
    Designed to scale to all Indian states while gracefully handling partial state failures.
    """
    if client is None:
        client = DataGovClient()

    target_states = states if states is not None else DEFAULT_FOCUS_STATES
    fetch_time = datetime.now(timezone.utc)
    result = FetchResult(fetch_timestamp=fetch_time)

    for state in target_states:
        try:
            state_records = fetch_state_market_prices(
                client=client,
                state=state,
                commodity=commodity,
                page_size=page_size,
                max_pages=max_pages_per_state,
                store_debug_json=store_debug_json,
                debug_dir=debug_dir
            )
            result.records.extend(state_records)
            result.successful_states.append(state)
        except Exception as e:
            logger.error(f"Failed to fetch market data for state '{state}': {e}")
            result.failed_states[state] = str(e)

    result.total_fetched = len(result.records)
    return result
