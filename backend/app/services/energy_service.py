from app.models.race import OurCarState


def evaluate_energy_and_fuel(car: OurCarState) -> dict:
    minimum_attack_reserve_mj = 1.3
    maximum_attack_deployment_mj = 1.5

    available_for_attack = max(
        0.0,
        car.ers_soc_mj - minimum_attack_reserve_mj
    )

    recommended_attack_deployment = min(
        maximum_attack_deployment_mj,
        available_for_attack
    )

    if car.ers_soc_mj < 1.3:
        energy_state = "CRITICAL"
    elif car.ers_soc_mj < 2.0:
        energy_state = "LOW"
    elif car.ers_soc_mj < 3.2:
        energy_state = "BALANCED"
    else:
        energy_state = "STRONG"

    if car.fuel_margin_kg < -0.5:
        fuel_state = "CRITICAL"
    elif car.fuel_margin_kg < 0:
        fuel_state = "LOW"
    elif car.fuel_margin_kg < 1.0:
        fuel_state = "TIGHT"
    else:
        fuel_state = "SAFE"

    attack_allowed = (
        car.ers_soc_mj >= minimum_attack_reserve_mj
        and car.fuel_margin_kg >= 0
    )

    return {
        "ers_soc_mj": car.ers_soc_mj,
        "energy_state": energy_state,
        "fuel_remaining_kg": car.fuel_remaining_kg,
        "fuel_margin_kg": car.fuel_margin_kg,
        "fuel_state": fuel_state,
        "attack_allowed": attack_allowed,
        "recommended_attack_deployment_mj": round(
            recommended_attack_deployment,
            2
        ),
        "minimum_reserve_mj": minimum_attack_reserve_mj
    }