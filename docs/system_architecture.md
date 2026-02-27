# System Architecture for OpenCLaw Greenhouse Automation

## 1. Core Goals

- Per-plant autonomy across heterogeneous plant types (soil and hydroponic).
- Closed-loop control from multimodal sensing (RGB + thermal + moisture + environment).
- Human-in-the-loop operation with direct overrides and emergency kill switch.
- Safe hardware control using command guards and actuator cooldown constraints.

## 2. High-Level Layers

1. **Ingestion Layer**
   - Thermal cameras (zonal canopy temperature map).
   - RGB cameras (plant ID, growth stage, visible stress).
   - Soil probes (moisture, EC where available).
   - Hydroponic probes (pH, EC, reservoir temperature, dissolved oxygen if available).
   - Ambient sensors (air temp, RH, CO2, light intensity).

2. **Perception & State Estimation Layer**
   - Camera inferencing pipeline:
     - Plant detection/segmentation.
     - Plant identity classification.
     - Health scoring (leaf color, wilting indicators, thermal anomalies).
   - Sensor fusion per plant:
     - Estimated water stress index.
     - Thermal stress score.
     - Nutrient deficiency likelihood.

3. **Control Policy Layer**
   - Rule-based baseline controller (safe default).
   - Optional optimizer/controller upgrade:
     - PID or model-predictive control for climate loops.
     - Contextual bandit/RL for irrigation/fertilization schedule tuning.
   - Safety policy wrapper:
     - Hard bounds on dosage, UV exposure, pump duty cycles.
     - Lockouts for suspicious sensors or low confidence camera outputs.

4. **Actuation Layer**
   - Per-plant valves/pumps for irrigation.
   - Fertigation pumps/dosing channels.
   - Lighting channels: white full-spectrum, red/blue supplemental, UV.
   - Hydro loops: refill, drain/exchange, circulation.

5. **Operations/UI Layer**
   - Dashboard with map/list of plants and health status.
   - Device control page with manual actions.
   - Agent approval mode (manual confirm) vs autonomous mode.
   - Kill switch and circuit-level emergency stop integration.

## 3. Integration Pattern with OpenCLaw

- OpenCLaw agent acts as orchestrator with tools:
  - `read_plant_state(plant_id)`
  - `issue_irrigation(plant_id, ml)`
  - `set_light(zone_id, channel, intensity, duration)`
  - `dose_fertilizer(line_id, ml)`
  - `hydro_exchange(system_id, percent)`
- Guardrail tool checks each action request before execution.
- Event bus (MQTT/NATS) enables decoupled, observable command/telemetry flow.

## 4. Reliability & Safety

- Three safety states:
  - `AUTONOMOUS`: full policy control.
  - `SUPERVISED`: policy proposes, operator confirms.
  - `SAFE_HOLD`: only minimal life-support actions.
- Kill switch behavior:
  - Instant stop of non-essential actuators.
  - Keep circulation or anti-dry-run protections where required.
- Sensor fault handling:
  - stale data timeout
  - cross-sensor consistency checks
  - degrade to conservative watering/lighting policy when confidence drops.

## 5. Commercial Hardware Interfacing

- Typical protocol adapters:
  - Modbus TCP/RTU for industrial IO/PLCs.
  - MQTT for edge gateways and telemetry.
  - REST/WebSocket for smart camera or controller APIs.
- Command confirmations should include:
  - command id
  - issued timestamp
  - acknowledged timestamp
  - measured effect (if available)
