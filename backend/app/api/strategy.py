import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.database import (
    RaceSnapshotRecord,
    RecommendationRecord
)
from app.models.race import RaceSnapshot
from app.services.strategy_engine import generate_recommendation

router = APIRouter(tags=["Strategy"])


@router.post("/strategy/recommend")
def recommend_strategy(
    snapshot: RaceSnapshot,
    db: Session = Depends(get_db)
):
    recommendation = generate_recommendation(snapshot)

    snapshot_record = RaceSnapshotRecord(
        race_id=snapshot.race_id,
        lap=snapshot.lap,
        total_laps=snapshot.total_laps,
        payload_json=json.dumps(snapshot.model_dump())
    )

    db.add(snapshot_record)
    db.flush()

    recommendation_record = RecommendationRecord(
        snapshot_id=snapshot_record.id,
        recommendation=recommendation["recommendation"],
        confidence=recommendation["confidence"],
        overtake_probability=recommendation["overtake_probability"],
        penalty_risk=recommendation["penalty_risk"],
        rule_status=recommendation["rule_status"],
        response_json=json.dumps(recommendation)
    )

    db.add(recommendation_record)
    db.commit()

    return {
        **recommendation,
        "database": {
            "snapshot_id": snapshot_record.id,
            "recommendation_id": recommendation_record.id
        }
    }

@router.get("/strategy/history")
def strategy_history(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    records = (
        db.query(RecommendationRecord)
        .order_by(RecommendationRecord.id.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "recommendation_id": record.id,
            "snapshot_id": record.snapshot_id,
            "recommendation": record.recommendation,
            "confidence": record.confidence,
            "overtake_probability": record.overtake_probability,
            "penalty_risk": record.penalty_risk,
            "rule_status": record.rule_status,
            "created_at": record.created_at
        }
        for record in records
    ]