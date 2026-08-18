from pathlib import Path

import pandas as pd

from app.models.race import (
    CarState,
    OurCarState,
    RaceControl,
    RaceSnapshot,
    TrackState,
)


BASE_DIR = Path(__file__).resolve().parent.parent.parent
EXPORT_DIR = BASE_DIR / "data" / "exports"


def load_monza_laps() -> pd.DataFrame:
    path = EXPORT_DIR / "monza_2023_race_laps.csv"

    if not path.exists():
        raise FileNotFoundError(
            f"Missing file: {path}. Run the FastF1 exporter first."
        )

    laps = pd.read_csv(path)

    for column in ["LapNumber", "Stint", "TyreLife", "Position"]:
        if column in laps.columns:
            laps[column] = pd.to_numeric(
                laps[column],
                errors="coerce",
            )

    return laps


def load_monza_weather() -> pd.DataFrame:
    path = EXPORT_DIR / "monza_2023_race_weather.csv"

    if not path.exists():
        raise FileNotFoundError(
            f"Missing file: {path}. Run the FastF1 exporter first."
        )

    return pd.read_csv(path)


def safe_int(value, default: int = 0) -> int:
    number = pd.to_numeric(value, errors="coerce")

    if pd.isna(number):
        return default

    return int(number)


def safe_float(value, default: float = 0.0) -> float:
    number = pd.to_numeric(value, errors="coerce")

    if pd.isna(number):
        return default

    return float(number)


def clean_compound(value) -> str:
    if pd.isna(value) or not value:
        return "MEDIUM"

    compound = str(value).upper()

    valid_compounds = {
        "SOFT",
        "MEDIUM",
        "HARD",
        "INTERMEDIATE",
        "WET",
    }

    if compound not in valid_compounds:
        return "MEDIUM"

    return compound


def calculate_tyre_grip(
    compound: str,
    tyre_life: float,
) -> float:
    base_grip = {
        "SOFT": 0.95,
        "MEDIUM": 0.88,
        "HARD": 0.82,
        "INTERMEDIATE": 0.72,
        "WET": 0.66,
    }.get(compound, 0.75)

    degradation_rate = {
        "SOFT": 0.020,
        "MEDIUM": 0.014,
        "HARD": 0.010,
        "INTERMEDIATE": 0.012,
        "WET": 0.010,
    }.get(compound, 0.012)

    grip = base_grip - tyre_life * degradation_rate

    return round(max(0.35, min(1.0, grip)), 2)


def calculate_pit_stops(
    laps: pd.DataFrame,
    driver: str,
    lap_number: int,
) -> int:
    if driver.startswith("NO_CAR"):
        return 0

    driver_laps = laps[
        (laps["Driver"] == driver)
        & (laps["LapNumber"] <= lap_number)
    ]

    if driver_laps.empty:
        return 0

    if "PitInTime" not in driver_laps.columns:
        return 0

    return int(driver_laps["PitInTime"].notna().sum())


def get_weather_snapshot(weather: pd.DataFrame) -> dict:
    defaults = {
        "air_temp_c": 25.0,
        "track_temp_c": 35.0,
        "rain_probability": 0.0,
        "track_condition": "DRY",
    }

    if weather.empty:
        return defaults

    row = weather.iloc[len(weather) // 2]

    air_temp = safe_float(row.get("AirTemp"), 25.0)
    track_temp = safe_float(row.get("TrackTemp"), 35.0)

    rainfall_value = row.get("Rainfall", False)
    rainfall = str(rainfall_value).lower() in {
        "true",
        "1",
        "yes",
    }

    return {
        "air_temp_c": round(air_temp, 1),
        "track_temp_c": round(track_temp, 1),
        "rain_probability": 0.8 if rainfall else 0.0,
        "track_condition": "WET" if rainfall else "DRY",
    }


def row_to_car_state(
    row: pd.Series,
    laps: pd.DataFrame,
    lap_number: int,
    is_our_car: bool = False,
    gap_ahead: float = 0.0,
    gap_behind: float = 0.0,
) -> CarState | OurCarState:
    driver = str(row.get("Driver", "UNKNOWN"))
    compound = clean_compound(row.get("Compound"))
    tyre_life = safe_float(row.get("TyreLife"), 0.0)

    raw_position = row.get("Position")

    if pd.isna(raw_position):
        position = None
    else:
        position = safe_int(raw_position, 20)

    common_data = {
        "position": position,
        "gap_s": None,
        "ers_soc_mj": 2.5,
        "tyre_compound": compound,
        "tyre_age_laps": max(0, int(tyre_life)),
        "tyre_grip": calculate_tyre_grip(
            compound,
            tyre_life,
        ),
        "pit_stops": calculate_pit_stops(
            laps,
            driver,
            lap_number,
        ),
        "engine_performance_factor": 0.98,
    }

    if is_our_car:
        if position is None:
            raise ValueError(
                "The selected driver must have a valid race position."
            )

        return OurCarState(
            **common_data,
            gap_to_ahead_s=gap_ahead,
            gap_to_behind_s=gap_behind,
            fuel_remaining_kg=24.0,
            fuel_margin_kg=0.5,
            tyre_deg_s_per_lap=0.05,
            engine_age_km=2000.0,
            reliability_risk=0.06,
        )

    return CarState(**common_data)


def create_monza_snapshot(
    driver: str = "VER",
    lap_number: int = 30,
) -> RaceSnapshot:
    laps = load_monza_laps()
    weather = load_monza_weather()

    lap_data = laps[
        laps["LapNumber"] == lap_number
    ].copy()

    if lap_data.empty:
        raise ValueError(
            f"No data found for lap {lap_number}."
        )

    lap_data = lap_data.dropna(
        subset=["Position", "Driver"]
    )

    lap_data["Position"] = lap_data["Position"].astype(int)
    lap_data = lap_data.sort_values("Position")

    our_rows = lap_data[
        lap_data["Driver"].astype(str).str.upper()
        == driver.upper()
    ]

    if our_rows.empty:
        available = ", ".join(
            sorted(lap_data["Driver"].astype(str).unique())
        )

        raise ValueError(
            f"Driver {driver} is not available on lap {lap_number}. "
            f"Available drivers: {available}"
        )

    our_row = our_rows.iloc[0]
    our_position = int(our_row["Position"])

    ahead_rows = lap_data[
        lap_data["Position"] == our_position - 1
    ]

    behind_rows = lap_data[
        lap_data["Position"] == our_position + 1
    ]

    estimated_gap_ahead = 0.8
    estimated_gap_behind = 1.3

    if ahead_rows.empty:
        ahead_row = our_row.copy()
        ahead_row["Driver"] = "NO_CAR_AHEAD"
        ahead_row["Position"] = None
    else:
        ahead_row = ahead_rows.iloc[0]

    if behind_rows.empty:
        behind_row = our_row.copy()
        behind_row["Driver"] = "NO_CAR_BEHIND"
        behind_row["Position"] = None
    else:
        behind_row = behind_rows.iloc[0]

    weather_data = get_weather_snapshot(weather)

    our_car = row_to_car_state(
        our_row,
        laps,
        lap_number,
        is_our_car=True,
        gap_ahead=(
            estimated_gap_ahead
            if not ahead_rows.empty
            else 999.0
        ),
        gap_behind=(
            estimated_gap_behind
            if not behind_rows.empty
            else 999.0
        ),
    )
    assert isinstance(our_car, OurCarState)

    car_ahead = row_to_car_state(
        ahead_row,
        laps,
        lap_number,
    )

    car_behind = row_to_car_state(
        behind_row,
        laps,
        lap_number,
    )

    return RaceSnapshot(
        race_id="monza_2023_race",
        lap=lap_number,
        total_laps=51,
        race_control=RaceControl(
            safety_car=False,
            virtual_safety_car=False,
            yellow_flag=False,
            red_flag=False,
        ),
        track=TrackState(
            name="Monza",
            track_condition=weather_data["track_condition"],
            air_temp_c=weather_data["air_temp_c"],
            track_temp_c=weather_data["track_temp_c"],
            rain_probability=weather_data["rain_probability"],
            slow_corners=4,
            fast_corners=7,
            overtaking_zone_ahead=True,
        ),
        our_car=our_car,
        car_ahead=car_ahead,
        car_behind=car_behind
    )