from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.market_price import MarketPrice
from app.models.crop import Crop
from app.schemas.commodity import CommodityItem


def get_commodities(
    db: Session,
    category: Optional[str] = None,
    state: Optional[str] = None
) -> List[CommodityItem]:
    """
    Returns distinct agricultural commodities with market metrics.
    Correlates with registered crops catalog for regional Kannada names.
    """
    # Fetch crop metadata map (name_en -> Crop)
    crops = db.query(Crop).all()
    crop_meta = {c.name_en.lower(): c for c in crops}

    query = (
        db.query(
            MarketPrice.commodity.label("name"),
            func.count(MarketPrice.id).label("record_count"),
            func.count(func.distinct(MarketPrice.market)).label("market_count"),
        )
        .group_by(MarketPrice.commodity)
        .order_by(MarketPrice.commodity.asc())
    )

    if state:
        query = query.filter(MarketPrice.state.ilike(f"%{state.strip()}%"))

    results = query.all()
    items: List[CommodityItem] = []

    for row in results:
        comm_name = row.name
        # Match crop catalog by substring
        matched_crop = next(
            (c for en_name, c in crop_meta.items() if en_name in comm_name.lower() or comm_name.lower() in en_name),
            None
        )

        item_cat = matched_crop.category if matched_crop else "Commodity"
        item_kn = matched_crop.name_kn if matched_crop else None

        if category and item_cat.lower() != category.strip().lower():
            continue

        items.append(
            CommodityItem(
                name=comm_name,
                name_kn=item_kn,
                category=item_cat,
                market_count=row.market_count,
                record_count=row.record_count,
            )
        )

    return items
