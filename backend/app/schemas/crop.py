from typing import Optional
from pydantic import BaseModel, ConfigDict


class CropBase(BaseModel):
    name_en: str
    name_kn: str
    category: str
    season: Optional[str] = None
    ideal_soil: Optional[str] = None


class CropCreate(CropBase):
    pass


class CropResponse(CropBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
