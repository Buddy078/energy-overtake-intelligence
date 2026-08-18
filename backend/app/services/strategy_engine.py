from app.services.pit_service import evaluate_pit_strategy
from app.services.energy_service import evaluate_energy_and_fuel
from app.services.tyre_service import estimate_tyre_state
from app.models.race import RaceSnapshot
from app.rules.fia_2026 import evaluate_race_control


def generate_recommendation(snapshot: RaceSnapshot) -> dict:
    car = snapshot.our_car
    ahead = snapshot.car_ahead
    behind = snapshot.car_behind

    no_car_ahead = ahead.position is None
    no_car_behind = behind.position is None

    our_tyre = estimate_tyre_state(car)
    ahead_tyre = estimate_tyre_state(ahead)

    energy_fuel = evaluate_energy_and_fuel(car)

    pit_strategy = evaluate_pit_strategy(
        snapshot,
        our_tyre,
        ahead_tyre
    )

    rule_check = evaluate_race_control(
        snapshot.race_control
    )

    blocked = not rule_check["allowed"]

    tyre_advantage = (
        car.tyre_grip - ahead.tyre_grip
    )

    energy_advantage = (
        car.ers_soc_mj - ahead.ers_soc_mj
    )

    viable_gap = (
        not no_car_ahead
        and car.gap_to_ahead_s <= 1.0
    )

    pressure_from_behind = (
        not no_car_behind
        and car.gap_to_behind_s <= 1.2
    )

    penalty_risk = "LOW"

    if snapshot.track.track_condition in {"WET", "DAMP"}:
        penalty_risk = "MEDIUM"

    if car.reliability_risk > 0.15:
        penalty_risk = "MEDIUM"

    if blocked:
        action = "HOLD_POSITION"
        confidence = 0.95
        deployment = 0.0
        rule_status = rule_check["status"]
        reasons = [rule_check["reason"]]
    elif energy_fuel["fuel_state"] == "CRITICAL":
        action = "FUEL_SAVE"
        confidence = 0.92
        deployment = 0.0
        rule_status = rule_check["status"]
        reasons = [
            "Fuel margin is critically negative.",
            "Lift-and-coast and energy recovery are required."
        ]
    elif energy_fuel["energy_state"] == "CRITICAL":
        action = "SAVE_ENERGY"
        confidence = 0.88
        deployment = 0.0
        rule_status = rule_check["status"]
        reasons = [
            "Electrical energy is below the defensive reserve.",
            "Prioritize harvesting and avoid attack deployment."
        ]
    elif pit_strategy["recommendation"] == "PIT_NOW":
        action = "PIT_NOW"
        confidence = pit_strategy["confidence"]
        deployment = 0.0
        rule_status = rule_check["status"]
        reasons = [pit_strategy["reason"]]

    elif (
        viable_gap
        and snapshot.track.overtaking_zone_ahead
        and tyre_advantage > 0.05
        and our_tyre["condition"] != "CLIFF_RISK"
        and energy_advantage > 0.8
        and energy_fuel["attack_allowed"]
    ):
        action = "PREPARE_OVERTAKE"
        confidence = 0.81
        deployment = energy_fuel["recommended_attack_deployment_mj"]
        rule_status = rule_check["status"]

        reasons = [
            "The car ahead is within a viable attack gap.",
            "Our tyre-grip estimate is better than the car ahead.",
            "Our energy state is stronger than the car ahead.",
            "An overtaking zone is approaching."
        ]

        if pressure_from_behind:
            reasons.append(
                "Retain energy reserve because the following car is "
                "within defensive range."
            )

    elif pressure_from_behind:
        action = "DEFEND_NORMAL"
        confidence = 0.74
        deployment = min(0.8, max(0.0, car.ers_soc_mj - 1.5))
        rule_status = rule_check["status"]

        reasons = [
            "The car behind is inside immediate pressure range.",
            "Prioritize traction and exit speed.",
            "Avoid late or multiple defensive moves."
        ]

    
    else:
        action = "MANAGE_TYRES_AND_ENERGY"
        
        confidence = 0.70
        deployment = 0.0
        rule_status = rule_check["status"]

        reasons = [
            "There is no high-value immediate overtaking opportunity.",
            "Preserve tyre performance and electrical energy."
        ]
        if our_tyre["condition"] == "CLIFF_RISK":
            action = "PIT_OR_MANAGE_TYRES"
            confidence = 0.86
            reasons.insert(
                0,
                "Our tyres are near the estimated performance cliff."
            )

    overtake_probability = max(
        0.0,
        min(
            1.0,
            0.35 + tyre_advantage + energy_advantage / 5
        )
    )

    return {
        "recommendation": action,
        "confidence": confidence,
        "overtake_probability": round(overtake_probability, 2),
        "defence_priority": (
            "MEDIUM" if pressure_from_behind else "LOW"
        ),
        "penalty_risk": penalty_risk,
        "rule_status": rule_status,
        "rule_check": {
            "severity": rule_check["severity"],
            "reason": rule_check["reason"]
        },
        "pit_strategy": pit_strategy,
        "energy_and_fuel": energy_fuel,
        "tyres": {
            "our_car": our_tyre,
            "car_ahead": ahead_tyre
        },

        "energy_plan": {
            "recommended_deployment_mj": deployment,
            "minimum_reserve_mj": energy_fuel["minimum_reserve_mj"]
        },
        "reasoning": reasons
        
    }   