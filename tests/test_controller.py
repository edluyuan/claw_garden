from datetime import datetime
import unittest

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


class ControllerTests(unittest.TestCase):
    def _plant_state(self, **kwargs) -> PlantState:
        profile = PlantProfile(
            plant_id="P1",
            zone_id="Z1",
            species="lettuce",
            growth_stage="veg",
            system_type="SOIL",
            moisture_target=0.5,
            canopy_temp_target_c=23.0,
            dli_target_mol_m2_day=16.0,
            ec_target=2.1,
            ph_target=6.1,
        )
        snapshot = SensorSnapshot(
            timestamp=datetime.utcnow(),
            moisture=0.25,
            canopy_temp_c=26.0,
            ambient_temp_c=27.0,
            humidity_pct=60.0,
            dli_today=7.0,
            ec=1.6,
            ph=6.7,
            confidence=0.95,
        )
        state = PlantState(
            profile=profile,
            latest=snapshot,
            ml_applied_today=100,
            fertilizer_ml_today=10,
            uv_minutes_today=0,
            minutes_since_last_irrigation=90,
            minutes_since_last_fertilization=600,
        )
        for key, value in kwargs.items():
            setattr(state, key, value)
        return state

    def test_autonomous_produces_actions(self):
        controller = BaselineController()
        state = self._plant_state()
        actions = controller.decide_actions(state, "AUTONOMOUS")
        kinds = {a.command_type for a in actions}
        self.assertIn("IRRIGATE", kinds)
        self.assertIn("FERTILIZE", kinds)
        self.assertIn("LIGHT", kinds)

    def test_kill_switch_blocks_dispatch(self):
        controller = BaselineController()
        orchestrator = GreenhouseOrchestrator(controller, SafetyGuard(), LoggingBackend())
        state = self._plant_state()
        zone = ZoneStatus(zone_id="Z1", mode="AUTONOMOUS", kill_switch_armed=True, updated_at=datetime.utcnow())
        tick = orchestrator.run_tick(state, zone)
        self.assertEqual(len(tick.dispatched), 0)


if __name__ == "__main__":
    unittest.main()
