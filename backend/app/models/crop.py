from sqlalchemy import Column, Integer, String
from app.core.database import Base
from app.models.base import TimestampMixin


class Crop(Base, TimestampMixin):
    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, index=True)
    name_en = Column(String(100), nullable=False, index=True)
    name_kn = Column(String(100), nullable=False, index=True)
    category = Column(String(50), nullable=False)  # e.g., Millet, Cereal, Pulse, Cash Crop
    season = Column(String(50), nullable=True)    # e.g., Kharif, Rabi, Summer
    ideal_soil = Column(String(100), nullable=True)
