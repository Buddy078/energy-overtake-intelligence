from typing import Literal
from pydantic import BaseModel, Field


class RaceControl(BaseModel):
    safety_car: bool = False
    virtual_safety_car: bool = False
    yellow_flag: bool = False
    red_flag: bool = False


class TrackState(BaseModel):
    name: str
    track_condition: Literal["DRY", "DAMP", "WET", "DRYING"]
    air_temp_c: float
    track_temp_c: float
    rain_probability: float = Field(ge=0, le=1)
    slow_corners: int = Field(ge=0)
    fast_corners: int = Field(ge=0)
    overtaking_zone_ahead: bool = False


class CarState(BaseModel):
    position: int | None = Field(default=None, ge=1, le=20)
    gap_s: float | None = Field(default=None, ge=0)
    ers_soc_mj: float = Field(ge=0, le=4)
    tyre_compound: Literal[
        "SOFT",
        "MEDIUM",
        "HARD",
        "INTERMEDIATE",
        "WET"
    ]
    tyre_age_laps: int = Field(ge=0)
    tyre_grip: float = Field(ge=0, le=1)
    pit_stops: int = Field(ge=0)
    engine_performance_factor: float = Field(ge=0.8, le=1.05)


class OurCarState(CarState):
    gap_to_ahead_s: float = Field(ge=0)
    gap_to_behind_s: float = Field(ge=0)
    fuel_remaining_kg: float = Field(ge=0)
    fuel_margin_kg: float
    tyre_deg_s_per_lap: float = Field(ge=0)
    engine_age_km: float = Field(ge=0)
    reliability_risk: float = Field(ge=0, le=1)


class RaceSnapshot(BaseModel):
    race_id: str
    lap: int = Field(ge=1)
    total_laps: int = Field(ge=1)
    race_control: RaceControl
    track: TrackState
    our_car: OurCarState
    car_ahead: CarState
    car_behind: CarState