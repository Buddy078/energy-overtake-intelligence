from fastapi import APIRouter, HTTPException

from app.services.fastf1_adapter import create_monza_snapshot
from app.services.strategy_engine import generate_recommendation


router = APIRouter(tags=["Historical Data"])


@router.get("/historical/monza-2023/recommendation")
def monza_2023_recommendation(
    driver: str = "VER",
    lap: int = 30
):
    try:
        snapshot = create_monza_snapshot(
            driver=driver.upper(),
            lap_number=lap
        )

        recommendation = generate_recommendation(snapshot)

        return {
            "source": {
                "event": "2023 Italian Grand Prix",
                "session": "Race",
                "driver": driver.upper(),
                "lap": lap,
                "data_type": "Historical FastF1 lap and weather data"
            },
            "snapshot": snapshot.model_dump(),
            "recommendation": recommendation
        }

    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )