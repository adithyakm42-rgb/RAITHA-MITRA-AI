import json
import logging
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field

from app.integrations.data_gov_client import RawGovernmentRecord

logger = logging.getLogger("raitha_mitra.validate_prices")


class ValidatedPriceRecord(BaseModel):
    """
    Structured record that has passed all integrity, numeric, and business rules.
    """
    state: str
    district: str
    market: str
    commodity: str
    variety: str
    arrival_date: date
    min_price: float
    max_price: float
    modal_price: float
    price_unit: str = "Rs/Quintal"
    raw_source: Dict[str, Any]


class RejectedRecordDTO(BaseModel):
    """
    DTO capturing an invalid record and its rejection root cause.
    """
    raw_record: Dict[str, Any]
    rejection_reason: str
    rejection_field: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ValidationSummary(BaseModel):
    valid_records: List[ValidatedPriceRecord] = Field(default_factory=list)
    rejected_records: List[RejectedRecordDTO] = Field(default_factory=list)
    total_processed: int = 0
    total_valid: int = 0
    total_rejected: int = 0


def parse_arrival_date(date_val: Any) -> Tuple[Optional[date], Optional[str]]:
    """
    Validates and parses various government date formats (DD/MM/YYYY, YYYY-MM-DD, DD-MM-YYYY).
    """
    if date_val is None:
        return None, "missing_or_invalid_date_type"

    if not isinstance(date_val, (str, date)):
        return None, "missing_or_invalid_date_type"

    if isinstance(date_val, date):
        return date_val, None

    date_str = date_val.strip()
    if not date_str:
        return None, "empty_date_string"

    formats = [
        "%d/%m/%Y",  # Standard Agmarknet format: 28/11/2026
        "%Y-%m-%d",  # ISO format: 2026-11-28
        "%d-%m-%Y",  # Hyphenated format: 28-11-2026
        "%d/%m/%y",  # 2-digit year format: 28/11/26
    ]

    for fmt in formats:
        try:
            parsed = datetime.strptime(date_str, fmt).date()
            # Ensure date is not unreasonably in the future
            today = datetime.now(timezone.utc).date()
            # Allow up to 1 day future for timezone differences
            if (parsed - today).days > 1:
                return None, f"future_arrival_date_{parsed.isoformat()}"
            return parsed, None
        except ValueError:
            continue

    return None, f"unparseable_date_format_{date_str}"


def parse_numeric_price(val: Any) -> Tuple[Optional[float], Optional[str]]:
    """
    Safely converts a government price string or number to float.
    """
    if val is None:
        return None, "missing_price"
    try:
        # Strip currency symbols and whitespace
        if isinstance(val, str):
            clean_str = val.replace("₹", "").replace(",", "").strip()
            if not clean_str:
                return None, "empty_price_string"
            price = float(clean_str)
        else:
            price = float(val)

        if price <= 0:
            return None, "negative_or_zero_price"

        return price, None
    except (ValueError, TypeError):
        return None, f"invalid_numeric_value_{val}"


def validate_single_record(record: RawGovernmentRecord | Dict[str, Any]) -> Tuple[Optional[ValidatedPriceRecord], Optional[RejectedRecordDTO]]:
    """
    Applies strict government agricultural price validation rules:
    - Verifies required non-empty fields (state, district, market, commodity)
    - Verifies valid positive prices
    - Verifies min_price <= max_price
    - Verifies min_price <= modal_price <= max_price
    - Validates date format and semantics
    """
    raw_dict = record.model_dump() if isinstance(record, RawGovernmentRecord) else dict(record)

    # 1. Missing required string fields
    required_str_fields = ["state", "district", "market", "commodity"]
    for field in required_str_fields:
        val = raw_dict.get(field)
        if not val or not str(val).strip():
            return None, RejectedRecordDTO(
                raw_record=raw_dict,
                rejection_reason=f"missing_required_field_{field}",
                rejection_field=field
            )

    # 2. Date parsing
    arrival_date, date_err = parse_arrival_date(raw_dict.get("arrival_date"))
    if date_err or arrival_date is None:
        return None, RejectedRecordDTO(
            raw_record=raw_dict,
            rejection_reason=date_err or "invalid_arrival_date",
            rejection_field="arrival_date"
        )

    # 3. Numeric price validations
    min_p, min_err = parse_numeric_price(raw_dict.get("min_price"))
    if min_err or min_p is None:
        return None, RejectedRecordDTO(
            raw_record=raw_dict,
            rejection_reason=min_err or "invalid_min_price",
            rejection_field="min_price"
        )

    max_p, max_err = parse_numeric_price(raw_dict.get("max_price"))
    if max_err or max_p is None:
        return None, RejectedRecordDTO(
            raw_record=raw_dict,
            rejection_reason=max_err or "invalid_max_price",
            rejection_field="max_price"
        )

    modal_p, modal_err = parse_numeric_price(raw_dict.get("modal_price"))
    if modal_err or modal_p is None:
        return None, RejectedRecordDTO(
            raw_record=raw_dict,
            rejection_reason=modal_err or "invalid_modal_price",
            rejection_field="modal_price"
        )

    # 4. Range logic: min <= max
    if min_p > max_p:
        return None, RejectedRecordDTO(
            raw_record=raw_dict,
            rejection_reason=f"min_price_exceeds_max_price_{min_p}_gt_{max_p}",
            rejection_field="min_price"
        )

    # 5. Modal price bounds: min <= modal <= max
    if modal_p < min_p or modal_p > max_p:
        return None, RejectedRecordDTO(
            raw_record=raw_dict,
            rejection_reason=f"modal_price_out_of_range_{modal_p}_not_in_{min_p}_{max_p}",
            rejection_field="modal_price"
        )

    variety = str(raw_dict.get("variety") or "Normal").strip()
    price_unit = str(raw_dict.get("price_unit") or "Rs/Quintal").strip()

    valid_record = ValidatedPriceRecord(
        state=str(raw_dict["state"]).strip(),
        district=str(raw_dict["district"]).strip(),
        market=str(raw_dict["market"]).strip(),
        commodity=str(raw_dict["commodity"]).strip(),
        variety=variety,
        arrival_date=arrival_date,
        min_price=min_p,
        max_price=max_p,
        modal_price=modal_p,
        price_unit=price_unit,
        raw_source=raw_dict
    )
    return valid_record, None


def validate_records(records: List[RawGovernmentRecord | Dict[str, Any]]) -> ValidationSummary:
    """
    Validates a batch of records, separating clean records from rejected records.
    Never invents missing market prices.
    """
    summary = ValidationSummary(total_processed=len(records))

    for rec in records:
        valid_rec, rejected_rec = validate_single_record(rec)
        if valid_rec is not None:
            summary.valid_records.append(valid_rec)
        elif rejected_rec is not None:
            summary.rejected_records.append(rejected_rec)

    summary.total_valid = len(summary.valid_records)
    summary.total_rejected = len(summary.rejected_records)
    logger.info(f"Validation complete: total={summary.total_processed}, valid={summary.total_valid}, rejected={summary.total_rejected}")
    return summary
