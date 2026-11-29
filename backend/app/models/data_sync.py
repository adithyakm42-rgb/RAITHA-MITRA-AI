import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import TimestampMixin


class DataSyncLog(Base, TimestampMixin):
    """
    Tracks government data ingestion executions, metrics, and health.
    Table: data_sync_logs
    """
    __tablename__ = "data_sync_logs"

    id = Column(Integer, primary_key=True, index=True)
    sync_id = Column(String(36), unique=True, index=True, default=lambda: str(uuid.uuid4()), nullable=False)
    start_time = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    end_time = Column(DateTime, nullable=True)
    
    # Status: 'running', 'success', 'partial', 'failed'
    status = Column(String(20), default="running", nullable=False, index=True)

    # Ingestion metrics
    records_fetched = Column(Integer, default=0, nullable=False)
    records_inserted = Column(Integer, default=0, nullable=False)
    records_updated = Column(Integer, default=0, nullable=False)
    records_rejected = Column(Integer, default=0, nullable=False)
    records_skipped = Column(Integer, default=0, nullable=False)

    # Metadata
    states_targeted = Column(String(255), nullable=True)
    trigger_type = Column(String(50), default="manual", nullable=False)  # 'manual', 'scheduler', 'api'
    error_details = Column(Text, nullable=True)

    # Relationship to rejected records
    rejected_items = relationship("RejectedRecord", back_populates="sync_log", cascade="all, delete-orphan")


class RejectedRecord(Base, TimestampMixin):
    """
    Stores invalid government records with rejection diagnostic reasons.
    Table: rejected_records
    """
    __tablename__ = "rejected_records"

    id = Column(Integer, primary_key=True, index=True)
    sync_log_id = Column(Integer, ForeignKey("data_sync_logs.id", ondelete="CASCADE"), nullable=True, index=True)
    
    # Untouched raw record preserved as JSON string
    raw_record = Column(Text, nullable=False)
    
    # Rejection diagnostics
    rejection_reason = Column(String(255), nullable=False, index=True)
    rejection_field = Column(String(100), nullable=True)
    rejection_timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    sync_log = relationship("DataSyncLog", back_populates="rejected_items")
