from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal, Optional

Mode = Literal["AUTONOMOUS", "SUPERVISED", "SAFE_HOLD"]
PlantSystem = Literal["SOIL", "HYDRO"]


@dataclass
class PlantProfile:
    plant_id: str
    zone_id: str
    species: str
    growth_stage: str
    system_type: PlantSystem
    moisture_target: float
    canopy_temp_target_c: float
    dli_target_mol_m2_day: float
    ph_target: Optional[float] = None
    ec_target: Optional[float] = None
    daily_irrigation_cap_ml: float = 1200.0
    max_single_irrigation_ml: float = 200.0
    min_irrigation_interval_min: int = 30
    max_daily_uv_min: int = 15


@dataclass
class SensorSnapshot:
    timestamp: datetime
    moisture: Optional[float]
    canopy_temp_c: Optional[float]
    ambient_temp_c: Optional[float]
    humidity_pct: Optional[float]
    dli_today: Optional[float] = None
    ec: Optional[float] = None
    ph: Optional[float] = None
    reservoir_temp_c: Optional[float] = None
    confidence: float = 1.0


@dataclass
class PlantState:
    profile: PlantProfile
    latest: SensorSnapshot
    ml_applied_today: float
    fertilizer_ml_today: float
    uv_minutes_today: int
    minutes_since_last_irrigation: int
    minutes_since_last_fertilization: int
    has_hardware_fault: bool = False
    fault_messages: list[str] = field(default_factory=list)


@dataclass
class LightCommandPayload:
    channel: Literal["WHITE", "RED_BLUE", "UV"]
    intensity_pct: int
    duration_min: int


@dataclass
class ActuationCommand:
    plant_id: str
    zone_id: str
    command_type: Literal["IRRIGATE", "FERTILIZE", "LIGHT", "HYDRO_EXCHANGE", "ALERT"]
    amount: float
    unit: str
    reason: str
    payload: Optional[LightCommandPayload] = None


@dataclass
class ZoneStatus:
    zone_id: str
    mode: Mode
    kill_switch_armed: bool
    updated_at: datetime
