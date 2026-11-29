from typing import Generic, TypeVar, Optional, Any
from datetime import date, datetime
from pydantic import BaseModel, Field

T = TypeVar("T")


class ResponseMeta(BaseModel):
    source: str = "AGMARKNET"
    data_as_of: Optional[date] = None
    retrieved_at: Optional[datetime] = None
    page: Optional[int] = None
    page_size: Optional[int] = None
    total_records: Optional[int] = None
    total_pages: Optional[int] = None


class APIResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T
    meta: Optional[ResponseMeta] = None
    error: Optional[str] = None
