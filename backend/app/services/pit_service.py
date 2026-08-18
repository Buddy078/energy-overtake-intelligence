from app.models.race import RaceSnapshot


def evaluate_pit_strategy(
    snapshot: RaceSnapshot,
    our_tyre: dict,
    ahead_tyre: dict
) -> dict:
    car = snapshot.our_car
    laps_remaining = snapshot.total_laps - snapshot.lap

    estimated_pit_loss_s = 21.0
    tyre_cliff = our_tyre["condition"] == "CLIFF_RISK"
    tyre_worn = our_tyre["condition"] == "WORN"

    ahead_cliff = ahead_tyre["condition"] == "CLIFF_RISK"
    no_car_ahead = snapshot.car_ahead.position == 0

    if no_car_ahead:
        ahead_cliff = False

    if snapshot.race_control.safety_car:
        estimated_pit_loss_s = 12.0

    if snapshot.race_control.virtual_safety_car:
        estimated_pit_loss_s = 15.0

    if tyre_cliff and laps_remaining > 3:
        action = "PIT_NOW"
        confidence = 0.90
        reason = (
            "Our tyres are at the estimated performance cliff and "
            "there are enough laps remaining to recover the pit-stop loss."
        )

    elif tyre_worn and laps_remaining > 8:
        action = "PIT_WINDOW_OPEN"
        confidence = 0.72
        reason = (
            "Our tyres are worn. A pit stop should be considered during "
            "the next clean traffic window."
        )

    elif ahead_cliff and not tyre_cliff:
        action = "EXTEND_STINT"
        confidence = 0.78
        reason = (
            "The car ahead is near its tyre performance cliff. "
            "Stay out and attempt to gain track position."
        )

    else:
        action = "HOLD_TRACK_POSITION"
        confidence = 0.65
        reason = (
            "Current tyre condition does not justify the estimated pit-lane time loss."
        )

    return {
        "recommendation": action,
        "confidence": confidence,
        "estimated_pit_loss_s": estimated_pit_loss_s,
        "laps_remaining": laps_remaining,
        "our_pit_stops": car.pit_stops,
        "ahead_pit_stops": snapshot.car_ahead.pit_stops,
        "reason": reason
    }