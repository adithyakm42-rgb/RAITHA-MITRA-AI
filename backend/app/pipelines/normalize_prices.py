import logging
import re
from typing import Dict, List, Optional
from pydantic import BaseModel

from app.pipelines.validate_prices import ValidatedPriceRecord
from app.models.market_price import generate_market_record_hash

logger = logging.getLogger("raitha_mitra.normalize_prices")

# Official State Name Map
STATE_CANONICAL_MAP: Dict[str, str] = {
    "karnataka": "Karnataka",
    "karnatka": "Karnataka",
    "kar": "Karnataka",
    "maharashtra": "Maharashtra",
    "maha": "Maharashtra",
    "mh": "Maharashtra",
    "andhra pradesh": "Andhra Pradesh",
    "tamil nadu": "Tamil Nadu",
    "telangana": "Telangana",
    "kerala": "Kerala",
    "gujarat": "Gujarat",
    "madhya pradesh": "Madhya Pradesh",
    "rajasthan": "Rajasthan",
    "punjab": "Punjab",
    "haryana": "Haryana",
    "uttar pradesh": "Uttar Pradesh",
    "bihar": "Bihar",
    "west bengal": "West Bengal",
    "odisha": "Odisha",
    "orissa": "Odisha",
}

# District Canonical Aliases (e.g. modernized Karnataka district names)
DISTRICT_CANONICAL_MAP: Dict[str, str] = {
    "mysore": "Mysuru",
    "mysuru": "Mysuru",
    "bangalore": "Bengaluru Urban",
    "bangalore rural": "Bengaluru Rural",
    "bengaluru": "Bengaluru Urban",
    "bengaluru urban": "Bengaluru Urban",
    "belgaum": "Belagavi",
    "belagavi": "Belagavi",
    "gulbarga": "Kalaburagi",
    "kalaburagi": "Kalaburagi",
    "shimoga": "Shivamogga",
    "shivamogga": "Shivamogga",
    "bijapur": "Vijayapura",
    "vijayapura": "Vijayapura",
    "chickmagalur": "Chikkamagaluru",
    "chikkamagaluru": "Chikkamagaluru",
    "bellary": "Ballari",
    "ballari": "Ballari",
    "hospet": "Vijayanagara",
    "poona": "Pune",
    "pune": "Pune",
    "bombay": "Mumbai",
    "nasik": "Nashik",
    "nashik": "Nashik",
    "ahmednagar": "Ahilyanagar",
}

# Market APMC Aliases
MARKET_ALIAS_MAP: Dict[str, str] = {
    "mandya(main)": "Mandya",
    "apmc mandya": "Mandya",
    "mandya apmc": "Mandya",
    "mysore (bandipalya)": "Mysuru (Bandipalya)",
    "yeshwanthpur(main)": "Yeshwanthpur",
    "apmc yeshwanthpur": "Yeshwanthpur",
    "lasalgaon(niphad)": "Lasalgaon",
    "niphad(lasalgaon)": "Lasalgaon",
    "kolar(apmc)": "Kolar",
    "kolar mandi": "Kolar",
}

# Commodity Canonical Mappings
COMMODITY_CANONICAL_MAP: Dict[str, str] = {
    "ragi": "Ragi (Finger Millet)",
    "ragi (finger millet)": "Ragi (Finger Millet)",
    "finger millet": "Ragi (Finger Millet)",
    "paddy(dhan)(common)": "Paddy (Common)",
    "paddy(common)": "Paddy (Common)",
    "paddy(dhan)(basmati)": "Paddy (Basmati)",
    "paddy": "Paddy (Common)",
    "tomato": "Tomato",
    "tamatar": "Tomato",
    "onion": "Onion",
    "pyaz": "Onion",
    "kanda": "Onion",
    "sugarcane": "Sugarcane",
    "ganna": "Sugarcane",
    "maize": "Maize",
    "makka": "Maize",
    "turmeric": "Turmeric",
    "haldi": "Turmeric",
    "cotton": "Cotton",
    "groundnut": "Groundnut",
}


class NormalizedPriceRecord(BaseModel):
    """
    Clean, standardized agricultural market record with full traceability.
    """
    state: str
    district: str
    market: str
    commodity: str
    variety: str
    arrival_date: ValidatedPriceRecord.__annotations__["arrival_date"]
    min_price: float
    max_price: float
    modal_price: float
    price_unit: str
    
    # Audit trail: Original raw source values
    source_state: str
    source_district: str
    source_market: str
    source_commodity: str
    source_variety: str

    # Deterministic composite hash
    record_hash: str


def clean_text(text: str) -> str:
    """Removes excess whitespace, internal tabs/newlines, and trims."""
    return re.sub(r"\s+", " ", str(text)).strip()


def normalize_state_name(raw_state: str) -> str:
    cleaned = clean_text(raw_state)
    lower = cleaned.lower()
    return STATE_CANONICAL_MAP.get(lower, cleaned.title())


def normalize_district_name(raw_district: str) -> str:
    cleaned = clean_text(raw_district)
    lower = cleaned.lower()
    return DISTRICT_CANONICAL_MAP.get(lower, cleaned.title())


def normalize_market_name(raw_market: str) -> str:
    cleaned = clean_text(raw_market)
    lower = cleaned.lower()
    if lower in MARKET_ALIAS_MAP:
        return MARKET_ALIAS_MAP[lower]

    # Clean redundant APMC labels while preserving sub-market names
    normalized = re.sub(r"\bAPMC\b", "", cleaned, flags=re.IGNORECASE).strip()
    normalized = re.sub(r"\bMandi\b", "", normalized, flags=re.IGNORECASE).strip()
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized.title() if normalized else cleaned.title()


def normalize_commodity_name(raw_commodity: str) -> str:
    cleaned = clean_text(raw_commodity)
    lower = cleaned.lower()
    return COMMODITY_CANONICAL_MAP.get(lower, cleaned.title())


def normalize_variety_name(raw_variety: Optional[str]) -> str:
    if not raw_variety or clean_text(raw_variety).lower() in ("na", "n/a", "other", "null", "none"):
        return "Normal"
    cleaned = clean_text(raw_variety)
    return cleaned.title()


def normalize_unit_and_prices(
    min_price: float,
    max_price: float,
    modal_price: float,
    raw_unit: Optional[str]
) -> tuple[float, float, float, str]:
    """
    Standardizes units to Rs/Quintal. Converts mathematically if unit is per Kg.
    """
    unit_str = clean_text(raw_unit or "Rs/Quintal").lower()

    # If unit is explicitly reported in Kg, convert to Quintal (1 Quintal = 100 Kg)
    if "kg" in unit_str and "quintal" not in unit_str and "qtl" not in unit_str:
        return round(min_price * 100.0, 2), round(max_price * 100.0, 2), round(modal_price * 100.0, 2), "Rs/Quintal"

    return round(min_price, 2), round(max_price, 2), round(modal_price, 2), "Rs/Quintal"


def normalize_single_record(record: ValidatedPriceRecord) -> NormalizedPriceRecord:
    """
    Normalizes a single validated record, preserving source values and generating unique hash.
    """
    norm_state = normalize_state_name(record.state)
    norm_district = normalize_district_name(record.district)
    norm_market = normalize_market_name(record.market)
    norm_commodity = normalize_commodity_name(record.commodity)
    norm_variety = normalize_variety_name(record.variety)

    min_p, max_p, modal_p, unit = normalize_unit_and_prices(
        record.min_price, record.max_price, record.modal_price, record.price_unit
    )

    record_hash = generate_market_record_hash(
        state=norm_state,
        district=norm_district,
        market=norm_market,
        commodity=norm_commodity,
        variety=norm_variety,
        arrival_date=record.arrival_date
    )

    return NormalizedPriceRecord(
        state=norm_state,
        district=norm_district,
        market=norm_market,
        commodity=norm_commodity,
        variety=norm_variety,
        arrival_date=record.arrival_date,
        min_price=min_p,
        max_price=max_p,
        modal_price=modal_p,
        price_unit=unit,
        source_state=record.state,
        source_district=record.district,
        source_market=record.market,
        source_commodity=record.commodity,
        source_variety=record.variety,
        record_hash=record_hash
    )


def normalize_records(records: List[ValidatedPriceRecord]) -> List[NormalizedPriceRecord]:
    """
    Batch normalization for validated records.
    """
    normalized = [normalize_single_record(r) for r in records]
    logger.info(f"Normalized {len(normalized)} agricultural price records.")
    return normalized
