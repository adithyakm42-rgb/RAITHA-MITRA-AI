from typing import Optional
from pydantic import BaseModel


class CommodityItem(BaseModel):
    name: str
    name_kn: Optional[str] = None
    category: Optional[str] = "Crop"
    market_count: int
    record_count: int
