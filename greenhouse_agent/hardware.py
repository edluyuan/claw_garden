from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from .models import ActuationCommand


@dataclass
class CommandResult:
    command: ActuationCommand
    accepted: bool
    backend: str
    issued_at: datetime
    details: str


class ActuatorBackend(ABC):
    @abstractmethod
    def send(self, command: ActuationCommand) -> CommandResult:
        raise NotImplementedError


class LoggingBackend(ActuatorBackend):
    """Development backend that records outgoing commands without touching hardware."""

    def send(self, command: ActuationCommand) -> CommandResult:
        return CommandResult(
            command=command,
            accepted=True,
            backend="logging",
            issued_at=datetime.utcnow(),
            details=f"simulated dispatch for {command.command_type} to {command.plant_id}",
        )
