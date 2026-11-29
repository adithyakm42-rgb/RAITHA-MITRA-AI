from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.crop import Crop
from app.schemas.crop import CropResponse, CropCreate

router = APIRouter()


@router.get("", response_model=List[CropResponse], summary="List Supported Crops")
def get_crops(
    category: Optional[str] = Query(None, description="Filter by crop category (Millet, Cereal, Pulse, Cash Crop)"),
    db: Session = Depends(get_db)
):
    """Returns catalog of Karnataka agricultural crops with bilingual names."""
    query = db.query(Crop)
    if category:
        query = query.filter(Crop.category.ilike(f"%{category}%"))
    return query.order_by(Crop.name_en.asc()).all()


@router.post("", response_model=CropResponse, status_code=status.HTTP_201_CREATED, summary="Register Crop")
def create_crop(
    crop_in: CropCreate,
    db: Session = Depends(get_db)
):
    crop = Crop(**crop_in.model_dump())
    db.add(crop)
    db.commit()
    db.refresh(crop)
    return crop
