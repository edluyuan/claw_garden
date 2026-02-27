# Operator UI Specification

## 1. Main Views

1. **Garden Map / Plant List**
   - Card per plant: species, stage, health score, last irrigation, current alerts.
   - Filter by zone, species, stress level, sensor quality.

2. **Plant Detail Page**
   - Live RGB and thermal feed.
   - Time series: moisture, canopy temp, EC/pH, DLI.
   - Action history and OpenCLaw rationale trace.

3. **Systems Panel**
   - Lighting channels and schedules.
   - Water/fertilizer line pressures, pump runtime, drain/exchange status.
   - Hydro reservoir status.

4. **Interventions Panel**
   - Manual commands (water now, dose now, lights override).
   - Agent-proposed actions requiring approval (supervised mode).
   - Global and zone kill switch controls.

## 2. Required UX Behaviors

- Prominent state badge: `AUTONOMOUS`, `SUPERVISED`, `SAFE_HOLD`.
- Every actuator action must show audit metadata:
  - who/what initiated it
  - reason/context
  - before/after sensor values
- Alert channel categories:
  - crop stress
  - hardware fault
  - data quality fault

## 3. Security & Governance

- Role-based access:
  - operator
  - agronomist
  - admin
- Dual-confirm for dangerous operations (e.g., prolonged UV override, bulk nutrient dump).
- Immutable event log for compliance and incident analysis.
