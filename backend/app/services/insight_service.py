from datetime import datetime, timezone
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.market_price import MarketPrice
from app.schemas.insight import InsightItem, MarketInsightsResponse


def generate_market_insights(
    db: Session,
    commodity: str,
    market: str
) -> MarketInsightsResponse:
    """
    Generates actionable, factual market insights supported by verified historical numbers.
    Never gives guaranteed financial or selling advice.
    """
    now = datetime.now(timezone.utc)
    today = now.date()
    insights: List[InsightItem] = []

    # 1. Fetch recent observations for this commodity and market
    records = (
        db.query(MarketPrice)
        .filter(
            MarketPrice.commodity.ilike(f"%{commodity.strip()}%"),
            MarketPrice.market.ilike(f"%{market.strip()}%"),
        )
        .order_by(desc(MarketPrice.arrival_date))
        .limit(7)
        .all()
    )

    if not records:
        insights.append(
            InsightItem(
                type="insufficient_data",
                title="No Market Data Available",
                description=f"No verified government price records found for {commodity} at {market}.",
                severity="warning",
                supporting_data={"commodity": commodity, "market": market, "records_found": 0},
            )
        )
        return MarketInsightsResponse(
            commodity=commodity,
            market=market,
            generated_at=now,
            insights=insights,
        )

    latest_record = records[0]

    # Check for outdated data
    days_old = (today - latest_record.arrival_date).days
    if days_old > 3:
        insights.append(
            InsightItem(
                type="outdated_data",
                title="Delayed Market Data",
                description=(
                    f"Latest reported observation is from {latest_record.arrival_date} ({days_old} days ago). "
                    "New mandi auction data may be pending publication by the APMC."
                ),
                severity="warning",
                supporting_data={
                    "latest_observation_date": str(latest_record.arrival_date),
                    "days_elapsed": days_old,
                },
            )
        )

    # 2. Check 3-day (or available window) trend
    if len(records) >= 2:
        # Use up to 3 most recent observation days
        trend_window = records[:min(3, len(records))]
        newest = trend_window[0]
        oldest = trend_window[-1]

        price_diff = newest.modal_price - oldest.modal_price
        pct_change = round((price_diff / oldest.modal_price) * 100, 1) if oldest.modal_price > 0 else 0.0

        if price_diff > 0:
            insights.append(
                InsightItem(
                    type="price_trend_increase",
                    title="Upward Price Movement",
                    description=(
                        f"Modal price increased by ₹{price_diff:g}/Quintal (+{pct_change}%) "
                        f"from ₹{oldest.modal_price:g} on {oldest.arrival_date} to ₹{newest.modal_price:g} on {newest.arrival_date}."
                    ),
                    severity="positive",
                    supporting_data={
                        "start_date": str(oldest.arrival_date),
                        "start_price": oldest.modal_price,
                        "end_date": str(newest.arrival_date),
                        "end_price": newest.modal_price,
                        "absolute_change": price_diff,
                        "percentage_change": pct_change,
                    },
                )
            )
        elif price_diff < 0:
            insights.append(
                InsightItem(
                    type="price_trend_decrease",
                    title="Downward Price Movement",
                    description=(
                        f"Modal price decreased by ₹{abs(price_diff):g}/Quintal ({pct_change}%) "
                        f"from ₹{oldest.modal_price:g} on {oldest.arrival_date} to ₹{newest.modal_price:g} on {newest.arrival_date}."
                    ),
                    severity="warning",
                    supporting_data={
                        "start_date": str(oldest.arrival_date),
                        "start_price": oldest.modal_price,
                        "end_date": str(newest.arrival_date),
                        "end_price": newest.modal_price,
                        "absolute_change": price_diff,
                        "percentage_change": pct_change,
                    },
                )
            )

        # 3. Check against multi-day average
        avg_modal = sum(r.modal_price for r in records) / len(records)
        diff_from_avg = round(latest_record.modal_price - avg_modal, 2)
        if diff_from_avg < -50:
            insights.append(
                InsightItem(
                    type="below_recent_average",
                    title="Trading Below Recent Average",
                    description=(
                        f"Current modal price of ₹{latest_record.modal_price:g} is ₹{abs(diff_from_avg):g} below "
                        f"the {len(records)}-observation average of ₹{avg_modal:.1f}/Quintal."
                    ),
                    severity="info",
                    supporting_data={
                        "current_modal": latest_record.modal_price,
                        "window_average": round(avg_modal, 2),
                        "difference": diff_from_avg,
                        "observation_count": len(records),
                    },
                )
            )
    else:
        insights.append(
            InsightItem(
                type="insufficient_data",
                title="Limited Historical Observations",
                description=(
                    f"Only 1 observation date ({latest_record.arrival_date}) is recorded for {commodity} at {market}. "
                    "Multi-day price trends require at least 2 historical observation dates."
                ),
                severity="info",
                supporting_data={"recorded_dates": [str(latest_record.arrival_date)]},
            )
        )

    # 4. Check for better alternative market in the same district or state
    alt_market_query = (
        db.query(MarketPrice)
        .filter(
            MarketPrice.commodity.ilike(f"%{commodity.strip()}%"),
            MarketPrice.market != latest_record.market,
            MarketPrice.modal_price > latest_record.modal_price,
        )
    )

    if latest_record.district:
        alt_district = alt_market_query.filter(MarketPrice.district.ilike(f"%{latest_record.district}%")).order_by(desc(MarketPrice.modal_price)).first()
    else:
        alt_district = None

    alt = alt_district or alt_market_query.order_by(desc(MarketPrice.modal_price)).first()

    if alt:
        alt_diff = round(alt.modal_price - latest_record.modal_price, 2)
        insights.append(
            InsightItem(
                type="better_alternate_market",
                title="Higher Modal Price in Alternate Mandi",
                description=(
                    f"Alternative APMC '{alt.market}' ({alt.district}) reported a modal price of ₹{alt.modal_price:g}/Quintal "
                    f"on {alt.arrival_date}, which is ₹{alt_diff:g}/Quintal higher than {latest_record.market}."
                ),
                severity="positive",
                supporting_data={
                    "alternate_market": alt.market,
                    "alternate_district": alt.district,
                    "alternate_price": alt.modal_price,
                    "alternate_date": str(alt.arrival_date),
                    "price_advantage": alt_diff,
                },
            )
        )

    return MarketInsightsResponse(
        commodity=commodity,
        market=market,
        generated_at=now,
        insights=insights,
    )
