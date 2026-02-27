# Control Algorithms (Baseline)

## 1. Plant-Centric State

Per plant, estimate:

- `moisture_deficit`: target moisture - measured moisture.
- `canopy_temp_delta`: canopy temperature - crop-specific ideal canopy temp.
- `vpd_delta`: vapor pressure deficit distance from target.
- `light_integral_gap`: expected DLI - achieved DLI.
- `nutrient_gap`: EC/pH deviation score and visual nutrient stress hint.

## 2. Confidence-Gated Decisions

Only permit aggressive actions when confidence is high:

- camera identity confidence above threshold.
- recent sensor freshness inside max age.
- no active hardware fault.

Else fallback to conservative profile (lower doses, shorter UV windows).

## 3. Irrigation Policy

1. Compute `irrigation_need_score`:
   - weighted sum of moisture deficit, canopy temp delta, and evapotranspiration proxy.
2. Convert score to ml using plant stage and substrate class.
3. Enforce bounds:
   - max single-shot volume.
   - minimum interval between shots.
   - daily max cap.
4. Post-action verify with moisture trend; if no response, raise clog/sensor alert.

## 4. Lighting Policy

- White/full-spectrum: maintain photoperiod and DLI targets per growth stage.
- UV: optional stress/quality protocol with strict max exposure envelope.
- Thermal coupling: if canopy overheating, dim intensity or shift schedule.

## 5. Fertilization/Fertigation Policy

- Soil plants:
  - scheduled low-dose feed + condition-based correction doses.
- Hydroponic:
  - maintain reservoir EC/pH targets via micro-dosing.
  - trigger partial exchange when drift persists or contamination risk increases.

## 6. Fallback & Safe Hold

When risk detected:

- suspend UV.
- reduce fertilizer dosing.
- switch irrigation to maintenance mode.
- require operator approval for high-impact actions.
