from pathlib import Path

file_path = Path("app/services/price_service.py")
content = file_path.read_text(encoding="utf-8")

model_import = "from app.models.historical_market_price import HistoricalMarketPrice\n"

if model_import not in content:
    content = content.replace(
        "from app.models.market_price import MarketPrice\n",
        "from app.models.market_price import MarketPrice\n" + model_import
    )

start = content.index("def get_price_history(")
end = content.index("\ndef compare_market_prices(", start)

new_function = '''def get_price_history(
    db: Session,
    commodity: str,
    market: str,
    days: int = 3,
) -> HistoricalPriceResponse:
    """
    Retrieves actual price history.
    AGMARKNET is preferred; CEDA supplements sparse AGMARKNET history.
    Missing prices are never fabricated.
    """

    live_records = (
        db.query(MarketPrice)
        .filter(
            MarketPrice.commodity.ilike(f"%{commodity.strip()}%"),
            MarketPrice.market.ilike(f"%{market.strip()}%"),
        )
        .order_by(desc(MarketPrice.arrival_date))
        .limit(days * 2)
        .all()
    )

    # Preserve the existing AGMARKNET behavior when sufficient live records exist.
    if len(live_records) >= 2:
        selected_records = live_records[:days]
        selected_records.sort(key=lambda r: r.arrival_date)

        start_date = selected_records[0].arrival_date
        end_date = selected_records[-1].arrival_date
        date_record_map = {r.arrival_date: r for r in selected_records}

        history_points: List[HistoricalPricePoint] = []
        current_date = start_date

        while current_date <= end_date:
            if current_date in date_record_map:
                rec = date_record_map[current_date]
                history_points.append(
                    HistoricalPricePoint(
                        observation_date=current_date,
                        modal_price=rec.modal_price,
                        min_price=rec.min_price,
                        max_price=rec.max_price,
                        status="recorded",
                    )
                )
            else:
                history_points.append(
                    HistoricalPricePoint(
                        observation_date=current_date,
                        modal_price=None,
                        min_price=None,
                        max_price=None,
                        status="missing_day",
                    )
                )
            current_date += timedelta(days=1)

        return HistoricalPriceResponse(
            commodity=commodity,
            market=market,
            days_requested=days,
            records_found=len(selected_records),
            status="complete",
            history=history_points,
        )

    # AGMARKNET is sparse: supplement using actual CEDA observations.
    ceda_records = (
        db.query(HistoricalMarketPrice)
        .filter(
            HistoricalMarketPrice.commodity.ilike(f"%{commodity.strip()}%"),
            HistoricalMarketPrice.market.ilike(f"%{market.strip()}%"),
        )
        .order_by(desc(HistoricalMarketPrice.observation_date))
        .limit(days * 2)
        .all()
    )

    combined = {}

    # Live AGMARKNET records take priority for the same observation date.
    for rec in live_records:
        combined[rec.arrival_date] = HistoricalPricePoint(
            observation_date=rec.arrival_date,
            modal_price=rec.modal_price,
            min_price=rec.min_price,
            max_price=rec.max_price,
            status="recorded",
        )

    for rec in ceda_records:
        if rec.observation_date not in combined:
            combined[rec.observation_date] = HistoricalPricePoint(
                observation_date=rec.observation_date,
                modal_price=rec.modal_price,
                min_price=rec.min_price,
                max_price=rec.max_price,
                status="recorded",
            )

    selected_points = sorted(
        combined.values(),
        key=lambda point: point.observation_date,
    )[-days:]

    result_status = "complete" if len(selected_points) >= 2 else "insufficient_history"

    return HistoricalPriceResponse(
        commodity=commodity,
        market=market,
        days_requested=days,
        records_found=len(selected_points),
        status=result_status,
        history=selected_points,
    )
'''

content = content[:start] + new_function + content[end:]

file_path.write_text(content, encoding="utf-8")
print("SUCCESS: get_price_history updated with CEDA fallback.")
print("Other service functions were preserved.")
