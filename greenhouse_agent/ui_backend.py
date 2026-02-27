from __future__ import annotations

from dataclasses import asdict

from .models import PlantState, ZoneStatus


def plant_card(state: PlantState) -> dict:
    return {
        "plant_id": state.profile.plant_id,
        "zone_id": state.profile.zone_id,
        "species": state.profile.species,
        "growth_stage": state.profile.growth_stage,
        "health": _simple_health_score(state),
        "alerts": state.fault_messages,
        "latest": asdict(state.latest),
    }


def zone_summary(zone: ZoneStatus, plant_states: list[PlantState]) -> dict:
    cards = [plant_card(s) for s in plant_states if s.profile.zone_id == zone.zone_id]
    return {
        "zone_id": zone.zone_id,
        "mode": zone.mode,
        "kill_switch_armed": zone.kill_switch_armed,
        "updated_at": zone.updated_at.isoformat(),
        "plants": cards,
    }


def _simple_health_score(state: PlantState) -> int:
    score = 100
    if state.latest.moisture is not None:
        score -= int(abs(state.profile.moisture_target - state.latest.moisture) * 100)
    if state.latest.canopy_temp_c is not None:
        score -= int(abs(state.profile.canopy_temp_target_c - state.latest.canopy_temp_c) * 5)
    score -= len(state.fault_messages) * 10
    return max(0, min(score, 100))
