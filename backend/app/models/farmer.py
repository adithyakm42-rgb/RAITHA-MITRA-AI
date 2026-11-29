from sqlalchemy import Column, Integer, String
from app.core.database import Base
from app.models.base import TimestampMixin


class Farmer(Base, TimestampMixin):
    __tablename__ = "farmers"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(15), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    preferred_language = Column(String(10), default="kn", nullable=False)  # 'kn' (Kannada) or 'en' (English)
    district = Column(String(100), nullable=False, index=True)
    taluk = Column(String(100), nullable=True)
    village = Column(String(100), nullable=True)
