from pathlib import Path

import fastf1
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "data" / "fastf1_cache"
EXPORT_DIR = BASE_DIR / "data" / "exports"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

fastf1.Cache.enable_cache(str(CACHE_DIR))

session = fastf1.get_session(2023, "Italian Grand Prix", "R")

session.load(
    laps=True,
    telemetry=False,
    weather=True,
    messages=False
)

lap_columns = [
    "Driver",
    "Team",
    "LapNumber",
    "Stint",
    "Compound",
    "TyreLife",
    "FreshTyre",
    "LapTime",
    "Sector1Time",
    "Sector2Time",
    "Sector3Time",
    "Position",
    "TrackStatus",
    "PitInTime",
    "PitOutTime"
]

available_columns = [
    column for column in lap_columns
    if column in session.laps.columns
]

laps = session.laps[available_columns].copy()

for column in [
    "LapTime",
    "Sector1Time",
    "Sector2Time",
    "Sector3Time",
    "PitInTime",
    "PitOutTime"
]:
    if column in laps.columns:
        laps[column] = laps[column].astype(str)

laps.to_csv(
    EXPORT_DIR / "monza_2023_race_laps.csv",
    index=False
)

weather = session.weather_data.copy()

for column in ["Time"]:
    if column in weather.columns:
        weather[column] = weather[column].astype(str)

weather.to_csv(
    EXPORT_DIR / "monza_2023_race_weather.csv",
    index=False
)

drivers = (
    session.results[
        [
            "Abbreviation",
            "FullName",
            "TeamName",
            "GridPosition",
            "Position",
            "Points",
            "Status"
        ]
    ]
    .copy()
)

drivers.to_csv(
    EXPORT_DIR / "monza_2023_race_results.csv",
    index=False
)

print("Export complete.")
print(f"Lap rows: {len(laps)}")
print(f"Weather rows: {len(weather)}")
print(f"Files saved in: {EXPORT_DIR}")
print("\nAvailable lap columns:")
print(", ".join(session.laps.columns))