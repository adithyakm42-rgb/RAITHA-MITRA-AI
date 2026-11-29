from datetime import date
from app.core.database import SessionLocal
from app.services.ceda_history_service import ingest_ceda_history

db = SessionLocal()

try:
    result = ingest_ceda_history(
        db=db,
        commodity_id=4,
        commodity_name="Maize",
        state_id=29,
        state_name="Karnataka",
        district_id=568,
        district_name="Shimoga",
        market_names={
            781: "Shimoga",
        },
        from_date=date(2024, 1, 1),
        to_date=date(2025, 12, 31),
    )

    print("\nIMPORT RESULT:")
    for key, value in result.items():
        print(f"{key}: {value}")

finally:
    db.close()
