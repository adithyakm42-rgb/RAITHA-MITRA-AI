from typing import List
from fastapi import APIRouter

from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.source import DataSourceInfo
from app.services.data_status_service import get_sources_info

router = APIRouter()


@router.get("", response_model=APIResponse[List[DataSourceInfo]], summary="Official Data Sources Metadata")
def list_sources():
    """
    Returns official government agricultural source metadata and publishing disclosures.
    """
    sources = get_sources_info()
    meta = ResponseMeta(
        source="OPEN_GOVERNMENT_DATA",
        total_records=len(sources)
    )
    return APIResponse(success=True, data=sources, meta=meta)
