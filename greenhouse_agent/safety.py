from __future__ import annotations

from dataclasses import dataclass

from .models import ActuationCommand, Mode


@dataclass
class SafetyLimits:
    max_irrigation_ml: float = 250.0
    max_fertilizer_ml: float = 50.0
    max_uv_duration_min: int = 15


class SafetyGuard:
    """Hard safety wrapper for all outgoing commands."""

    def __init__(self, limits: SafetyLimits | None = None):
        self.limits = limits or SafetyLimits()

    def filter_commands(self, mode: Mode, kill_switch_armed: bool, commands: list[ActuationCommand]) -> list[ActuationCommand]:
        if kill_switch_armed:
            return []

        safe: list[ActuationCommand] = []
        for cmd in commands:
            if cmd.command_type == "IRRIGATE" and cmd.amount > self.limits.max_irrigation_ml:
                continue
            if cmd.command_type == "FERTILIZE" and cmd.amount > self.limits.max_fertilizer_ml:
                continue
            if cmd.command_type == "LIGHT" and cmd.payload and cmd.payload.channel == "UV":
                if cmd.payload.duration_min > self.limits.max_uv_duration_min:
                    continue

            if mode == "SUPERVISED" and cmd.command_type in {"FERTILIZE", "HYDRO_EXCHANGE"}:
                cmd.reason = f"requires operator approval: {cmd.reason}"

            safe.append(cmd)

        return safe
