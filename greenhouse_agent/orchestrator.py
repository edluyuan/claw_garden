from __future__ import annotations

from dataclasses import dataclass

from .control_engine import BaselineController
from .hardware import ActuatorBackend, CommandResult
from .models import Mode, PlantState, ZoneStatus
from .safety import SafetyGuard


@dataclass
class TickResult:
    plant_id: str
    proposed: int
    dispatched: list[CommandResult]


class GreenhouseOrchestrator:
    def __init__(
        self,
        controller: BaselineController,
        safety: SafetyGuard,
        backend: ActuatorBackend,
    ):
        self.controller = controller
        self.safety = safety
        self.backend = backend

    def run_tick(self, state: PlantState, zone: ZoneStatus) -> TickResult:
        proposed = self.controller.decide_actions(state, zone.mode)
        safe = self.safety.filter_commands(zone.mode, zone.kill_switch_armed, proposed)
        dispatched = [self.backend.send(command) for command in safe]
        return TickResult(plant_id=state.profile.plant_id, proposed=len(proposed), dispatched=dispatched)


def mode_from_flags(autonomous_enabled: bool, supervised_enabled: bool) -> Mode:
    if autonomous_enabled:
        return "AUTONOMOUS"
    if supervised_enabled:
        return "SUPERVISED"
    return "SAFE_HOLD"
