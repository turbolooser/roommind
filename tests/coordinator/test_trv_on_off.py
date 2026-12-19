"""Fork trv_on_off: a room heated only by setpoint TRVs opens them fully or not at all.

Thomas 19.12.2026: "100 % Auf/Zu, null proportional" — a partial power_fraction made
RoomMind send intermediate setpoints (20.5, 26.0, 29.0 °C), which a TRV turns into a
part-open valve.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.roommind.const import MODE_COOLING, MODE_HEATING, MODE_IDLE
from custom_components.roommind.control.mpc_controller import MPCController, trv_on_off_power

from .conftest import SAMPLE_ROOM, _create_coordinator, _make_store_mock, make_mock_states_get


class TestTrvOnOffPower:
    @pytest.mark.parametrize("pf", [0.0, 0.05, 0.3, 0.63, 0.99, 1.0])
    def test_heating_trv_room_runs_at_full_power(self, pf):
        assert trv_on_off_power(MODE_HEATING, pf, enabled=True, has_trvs=True, acs_can_heat=False) == 1.0

    @pytest.mark.parametrize("mode", [MODE_IDLE, MODE_COOLING])
    def test_idle_and_cooling_keep_their_power(self, mode):
        assert trv_on_off_power(mode, 0.0, enabled=True, has_trvs=True, acs_can_heat=False) == 0.0
        assert trv_on_off_power(mode, 0.4, enabled=True, has_trvs=True, acs_can_heat=False) == 0.4

    def test_disabled_keeps_upstream_proportional_power(self):
        assert trv_on_off_power(MODE_HEATING, 0.3, enabled=False, has_trvs=True, acs_can_heat=False) == 0.3

    def test_heat_capable_ac_keeps_proportional_power(self):
        assert trv_on_off_power(MODE_HEATING, 0.3, enabled=True, has_trvs=True, acs_can_heat=True) == 0.3

    def test_room_without_trvs_is_untouched(self):
        assert trv_on_off_power(MODE_HEATING, 0.3, enabled=True, has_trvs=False, acs_can_heat=False) == 0.3


def _trv_room() -> dict:
    return {
        **SAMPLE_ROOM,
        "temperature_sensor": "sensor.living_room_temp",
        "devices": [
            {
                "entity_id": "climate.living_room",
                "type": "trv",
                "role": "auto",
                "heating_system_type": "radiator",
                "idle_action": "off",
                "idle_fan_mode": "low",
                "setpoint_mode": "proportional",
            }
        ],
        "heating_system_type": "radiator",
        "thermostats": ["climate.living_room"],
        "comfort_temp": 21.0,
        "eco_temp": 17.0,
        "comfort_heat": 21.0,
        "eco_heat": 17.0,
        "comfort_cool": 24.0,
        "eco_cool": 27.0,
    }


async def _run(hass, mock_config_entry, settings: dict, pf: float):
    room = _trv_room()
    store = _make_store_mock({room["area_id"]: room}, settings={**settings})
    hass.data = {"roommind": {"store": store}}
    hass.states.get = MagicMock(
        side_effect=make_mock_states_get(
            temp="19.0",
            humidity="55.0",
            schedule_state="on",
            outdoor_temp="5.0",
            extra={
                "climate.living_room": (
                    "heat",
                    {
                        "current_temperature": 19.0,
                        "temperature": 21.0,
                        "min_temp": 5.0,
                        "max_temp": 30.0,
                        "target_temp_step": 0.5,
                    },
                ),
            },
        )
    )
    hass.services.async_call = AsyncMock()
    coordinator = _create_coordinator(hass, mock_config_entry)
    with patch.object(MPCController, "async_evaluate", AsyncMock(return_value=(MODE_HEATING, pf))):
        result = await coordinator._async_update_data()
    temps = [
        c.args[2]["temperature"]
        for c in hass.services.async_call.call_args_list
        if c.args[:2] == ("climate", "set_temperature") and c.args[2].get("entity_id") == "climate.living_room"
    ]
    return result["rooms"][room["area_id"]], temps


class TestCoordinatorTrvOnOff:
    @pytest.mark.asyncio
    async def test_partial_power_sends_the_boost_setpoint(self, hass, mock_config_entry):
        room, temps = await _run(hass, mock_config_entry, {"trv_on_off": True}, 0.3)
        assert temps and set(temps) == {29.5}
        assert room["heating_power"] == 100
        assert room["device_setpoint"] == 29.5

    @pytest.mark.asyncio
    async def test_off_keeps_the_proportional_setpoint(self, hass, mock_config_entry):
        room, temps = await _run(hass, mock_config_entry, {"trv_on_off": False}, 0.3)
        # 19.0 + 0.3 * (29.5 - 19.0) = 22.15 -> an intermediate setpoint, as upstream
        assert temps and all(t < 29.5 for t in temps)
        assert room["heating_power"] == 30
