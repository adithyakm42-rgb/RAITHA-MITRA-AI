from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.market import StateItem
from app.services.market_service import get_states

router = APIRouter()


@router.get("", response_model=APIResponse[List[StateItem]], summary="Get Available States")
def list_states(db: Session = Depends(get_db)):
    """
    Returns distinct Indian states with market price coverage and active APMC counts.
    """
    states = get_states(db)
    meta = ResponseMeta(
        source="AGMARKNET",
        total_records=len(states),
    )
    return APIResponse(success=True, data=states, meta=meta)
