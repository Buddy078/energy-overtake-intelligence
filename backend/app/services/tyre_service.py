from app.models.race import CarState, OurCarState


def estimate_tyre_state(car: CarState | OurCarState) -> dict:
    compound_limits = {
        "SOFT": 18,
        "MEDIUM": 28,
        "HARD": 38,
        "INTERMEDIATE": 30,
        "WET": 25
    }

    limit = compound_limits[car.tyre_compound]
    age_ratio = car.tyre_age_laps / limit

    if age_ratio < 0.35:
        condition = "FRESH"
    elif age_ratio < 0.70:
        condition = "STABLE"
    elif age_ratio < 0.90:
        condition = "WORN"
    else:
        condition = "CLIFF_RISK"

    estimated_pace_loss = round(
        max(0.0, age_ratio - 0.15) * 1.8,
        3
    )

    return {
        "compound": car.tyre_compound,
        "age_laps": car.tyre_age_laps,
        "condition": condition,
        "estimated_pace_loss_s": estimated_pace_loss,
        "grip_level": car.tyre_grip,
        "remaining_life_ratio": round(
            max(0.0, 1.0 - age_ratio),
            2
        )
    }