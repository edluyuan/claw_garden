from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .models import ActuationCommand, LightCommandPayload, Mode, PlantState


@dataclass
class ControlConfig:
    min_confidence: float = 0.7
    moisture_weight: float = 0.65
    thermal_weight: float = 0.25
    dli_weight: float = 0.10
    irrigation_trigger_score: float = 0.15
    fertilizer_trigger_score: float = 0.12
    uv_temp_gate_c: float = 2.0
    max_fertilizer_single_ml: float = 40.0
    min_fertilization_interval_min: int = 180


class BaselineController:
    def __init__(self, config: Optional[ControlConfig] = None):
        self.config = config or ControlConfig()

    def decide_actions(self, state: PlantState, mode: Mode) -> list[ActuationCommand]:
        if mode == "SAFE_HOLD":
            return []
        if state.has_hardware_fault:
            return [
                ActuationCommand(
                    plant_id=state.profile.plant_id,
                    zone_id=state.profile.zone_id,
                    command_type="ALERT",
                    amount=1,
                    unit="event",
                    reason=f"hardware fault present: {', '.join(state.fault_messages) or 'unknown'}",
                )
            ]
        if state.latest.confidence < self.config.min_confidence:
            return []

        decisions: list[ActuationCommand] = []
        irrigation = self.decide_irrigation(state, mode)
        if irrigation:
            decisions.append(irrigation)

        fertilizer = self.decide_fertilization(state, mode)
        if fertilizer:
            decisions.append(fertilizer)

        lighting = self.decide_lighting(state, mode)
        if lighting:
            decisions.append(lighting)

        hydro = self.decide_hydro_exchange(state, mode)
        if hydro:
            decisions.append(hydro)

        return decisions

    def decide_irrigation(self, state: PlantState, mode: Mode) -> Optional[ActuationCommand]:
        if state.latest.moisture is None:
            return None

        moisture_deficit = state.profile.moisture_target - state.latest.moisture
        thermal_delta = self._thermal_delta(state)
        dli_gap = self._dli_gap(state)

        need_score = (
            self.config.moisture_weight * max(0.0, moisture_deficit)
            + self.config.thermal_weight * max(0.0, thermal_delta) * 0.1
            + self.config.dli_weight * max(0.0, dli_gap) * 0.05
        )

        if need_score < self.config.irrigation_trigger_score:
            return None
        if state.minutes_since_last_irrigation < state.profile.min_irrigation_interval_min:
            return None

        remaining_daily = state.profile.daily_irrigation_cap_ml - state.ml_applied_today
        if remaining_daily <= 0:
            return None

        if mode == "SUPERVISED":
            cap = state.profile.max_single_irrigation_ml * 0.6
        else:
            cap = state.profile.max_single_irrigation_ml

        requested_ml = min(cap, remaining_daily, max(10.0, need_score * cap))
        return ActuationCommand(
            plant_id=state.profile.plant_id,
            zone_id=state.profile.zone_id,
            command_type="IRRIGATE",
            amount=round(requested_ml, 2),
            unit="ml",
            reason=(
                f"need_score={need_score:.2f} moisture={state.latest.moisture:.2f} "
                f"target={state.profile.moisture_target:.2f} thermal_delta={thermal_delta:.2f}"
            ),
        )

    def decide_fertilization(self, state: PlantState, mode: Mode) -> Optional[ActuationCommand]:
        if state.minutes_since_last_fertilization < self.config.min_fertilization_interval_min:
            return None
        if state.latest.ec is None and state.latest.ph is None:
            return None

        ec_gap = 0.0
        ph_gap = 0.0
        if state.profile.ec_target is not None and state.latest.ec is not None:
            ec_gap = max(0.0, state.profile.ec_target - state.latest.ec)
        if state.profile.ph_target is not None and state.latest.ph is not None:
            ph_gap = abs(state.profile.ph_target - state.latest.ph) * 0.2

        trigger = ec_gap + ph_gap
        if trigger < self.config.fertilizer_trigger_score:
            return None

        dose_ml = min(self.config.max_fertilizer_single_ml, max(5.0, trigger * 40.0))
        if mode == "SUPERVISED":
            dose_ml *= 0.5

        return ActuationCommand(
            plant_id=state.profile.plant_id,
            zone_id=state.profile.zone_id,
            command_type="FERTILIZE",
            amount=round(dose_ml, 2),
            unit="ml",
            reason=f"fertilizer_trigger={trigger:.2f} ec_gap={ec_gap:.2f} ph_gap={ph_gap:.2f}",
        )

    def decide_lighting(self, state: PlantState, mode: Mode) -> Optional[ActuationCommand]:
        dli_gap = self._dli_gap(state)
        if dli_gap <= 0:
            return None

        thermal_delta = self._thermal_delta(state)
        base_intensity = 70 if mode == "AUTONOMOUS" else 50
        if thermal_delta > self.config.uv_temp_gate_c:
            base_intensity = min(base_intensity, 45)

        duration = max(15, int(min(120, dli_gap * 45)))

        payload = LightCommandPayload(channel="WHITE", intensity_pct=base_intensity, duration_min=duration)
        return ActuationCommand(
            plant_id=state.profile.plant_id,
            zone_id=state.profile.zone_id,
            command_type="LIGHT",
            amount=base_intensity,
            unit="pct",
            reason=f"dli_gap={dli_gap:.2f} thermal_delta={thermal_delta:.2f}",
            payload=payload,
        )

    def decide_hydro_exchange(self, state: PlantState, mode: Mode) -> Optional[ActuationCommand]:
        if state.profile.system_type != "HYDRO":
            return None
        if state.latest.ec is None or state.profile.ec_target is None:
            return None

        drift = abs(state.latest.ec - state.profile.ec_target)
        if drift < 0.8:
            return None

        percent = 10.0 if mode == "SUPERVISED" else 20.0
        return ActuationCommand(
            plant_id=state.profile.plant_id,
            zone_id=state.profile.zone_id,
            command_type="HYDRO_EXCHANGE",
            amount=percent,
            unit="percent",
            reason=f"ec_drift={drift:.2f} from target={state.profile.ec_target:.2f}",
        )

    @staticmethod
    def _thermal_delta(state: PlantState) -> float:
        if state.latest.canopy_temp_c is None:
            return 0.0
        return state.latest.canopy_temp_c - state.profile.canopy_temp_target_c

    @staticmethod
    def _dli_gap(state: PlantState) -> float:
        if state.latest.dli_today is None:
            return 0.0
        return max(0.0, state.profile.dli_target_mol_m2_day - state.latest.dli_today)
