# OpenCLaw Greenhouse Agent

A concrete implementation starter for an OpenCLaw-based autonomous greenhouse controller.

## Implemented components

- **Architecture docs** in `docs/`
  - `system_architecture.md`
  - `control_algorithms.md`
  - `ui_spec.md`
- **Control package** in `greenhouse_agent/`
  - Typed domain models for plant state, sensor snapshots, commands, and zone modes.
  - Baseline controller that proposes irrigation, fertilization, lighting, and hydro exchange actions.
  - Safety guard layer that enforces command hard-limits and kill-switch behavior.
  - Orchestrator that runs decision + safety + dispatch in one tick.
  - Hardware backend abstraction with a `LoggingBackend` development adapter.
  - UI serialization helpers for plant cards and zone summaries.

## Quick usage example

```python
from datetime import datetime

from greenhouse_agent import (
    BaselineController,
    GreenhouseOrchestrator,
    LoggingBackend,
    PlantProfile,
    PlantState,
    SafetyGuard,
    SensorSnapshot,
    ZoneStatus,
)

controller = BaselineController()
safety = SafetyGuard()
backend = LoggingBackend()
orchestrator = GreenhouseOrchestrator(controller, safety, backend)

profile = PlantProfile(
    plant_id="A-12",
    zone_id="zone-1",
    species="tomato",
    growth_stage="vegetative",
    system_type="SOIL",
    moisture_target=0.42,
    canopy_temp_target_c=24.0,
    dli_target_mol_m2_day=18.0,
)

state = PlantState(
    profile=profile,
    latest=SensorSnapshot(
        timestamp=datetime.utcnow(),
        moisture=0.25,
        canopy_temp_c=27.0,
        ambient_temp_c=28.0,
        humidity_pct=62.0,
        dli_today=8.5,
        confidence=0.95,
    ),
    ml_applied_today=300,
    fertilizer_ml_today=20,
    uv_minutes_today=0,
    minutes_since_last_irrigation=60,
    minutes_since_last_fertilization=300,
)

zone = ZoneStatus(zone_id="zone-1", mode="AUTONOMOUS", kill_switch_armed=False, updated_at=datetime.utcnow())
result = orchestrator.run_tick(state, zone)
print(result)
```

## Next integrations

1. Replace `LoggingBackend` with Modbus/MQTT/REST hardware adapters.
2. Feed plant IDs and health scores from RGB/thermal model inference.
3. Persist telemetry/commands to a time-series store for dashboards and tuning.
4. Implement supervised approvals in UI + API layer.
