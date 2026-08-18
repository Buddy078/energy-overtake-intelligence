def evaluate_race_control(race_control):
    if race_control.red_flag:
        return {
            "allowed": False,
            "status": "RESTRICTED",
            "severity": "CRITICAL",
            "reason": "Red-flag conditions: the session is suspended."
        }

    if race_control.safety_car:
        return {
            "allowed": False,
            "status": "RESTRICTED",
            "severity": "HIGH",
            "reason": (
                "Safety Car conditions: normal overtaking strategy is restricted. "
                "Follow race-control instructions."
            )
        }

    if race_control.virtual_safety_car:
        return {
            "allowed": False,
            "status": "RESTRICTED",
            "severity": "HIGH",
            "reason": (
                "Virtual Safety Car conditions: maintain the required delta "
                "and do not initiate a normal attack."
            )
        }

    if race_control.yellow_flag:
        return {
            "allowed": False,
            "status": "RESTRICTED",
            "severity": "HIGH",
            "reason": (
                "Yellow-flag conditions: reduce speed and do not overtake."
            )
        }

    return {
        "allowed": True,
        "status": "PERMITTED",
        "severity": "NONE",
        "reason": (
            "No race-control restriction blocks an attack recommendation."
        )
    }