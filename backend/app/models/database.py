from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database import Base


class RaceSnapshotRecord(Base):
    __tablename__ = "race_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    race_id = Column(String, nullable=False, index=True)
    lap = Column(Integer, nullable=False)
    total_laps = Column(Integer, nullable=False)
    payload_json = Column(Text, nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )


class RecommendationRecord(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    snapshot_id = Column(Integer, nullable=False, index=True)
    recommendation = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    overtake_probability = Column(Float, nullable=False)
    penalty_risk = Column(String, nullable=False)
    rule_status = Column(String, nullable=False)
    response_json = Column(Text, nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )