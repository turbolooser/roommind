"""Fan-mode control (fork) in the coordinator cycle: off by default, one send per change."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from custom_components.roommind.const import DOMAIN
from custom_components.roommind.control.mpc_controller import clear_command_cache

from .conftest import SAMPLE_ROOM, _create_coordinator, _make_store_mock, make_mock_states_get

AREA = "living_room_abc12345"
AC = "climate.living_ac"
TEMP = "sensor.living_room_temp"
PRESENCE = "binary_sensor.living_presence"
FAN_MODES = ["auto", "night", "low", "high"]

AC_DEVICE = {
    "entity_id": AC,
    "type": "ac",
    "role": "auto",
    "heating_system_type": "",
    "active_fan_mode": "auto",
    "quiet_fan_mode": "night",
}
ROOM = {
    **SAMPLE_ROOM,
    "acs": [AC],
    "devices": [*SAMPLE_ROOM["devices"], AC_DEVICE],
    "fan_mode_control": True,
    "fan_presence_sensors": [PRESENCE],
    "fan_absent_mode": "active",
}


@pytest.fixture(autouse=True)
def _clean():
    clear_command_cache()
    yield
    clear_command_cache()


def _setup(hass, mock_config_entry, room, temp="18.0", presence="off", ac_fan="night"):
    store = _make_store_mock({AREA: room})
    hass.data = {DOMAIN: {"store": store}}
    readings = {TEMP: temp, PRESENCE: presence}
    ac = SimpleNamespace(
        state="heat",
        attributes={
            "hvac_modes": ["off", "heat", "cool", "auto"],
            "fan_modes": FAN_MODES,
            "fan_mode": ac_fan,
            "temperature": 21.0,
            "current_temperature": 18.0,
            "min_temp": 10,
            "max_temp": 30,
            "target_temp_step": 0.5,
        },
    )
    base = make_mock_states_get(temp=temp)

    def get(eid):
        if eid == AC:
            return ac
        if eid in readings:
            value = readings[eid]
            return None if value is None else SimpleNamespace(state=value, attributes={})
        return base(eid)

    hass.states.get = get
    calls = []

    async def _call(domain, service, data, **_kw):
        calls.append((service, dict(data)))
        if service == "set_fan_mode":
            ac.attributes["fan_mode"] = data["fan_mode"]

    hass.services.async_call = AsyncMock(side_effect=_call)
    coordinator = _create_coordinator(hass, mock_config_entry)
    return coordinator, readings, ac, calls


def _fan(calls):
    return [d["fan_mode"] for s, d in calls if s == "set_fan_mode"]


async def _cycle(coordinator):
    return (await coordinator._async_update_data())["rooms"][AREA]


@pytest.mark.asyncio
async def test_feature_off_sends_no_fan_mode(hass, mock_config_entry):
    room = {**ROOM, "fan_mode_control": False}
    coordinator, _, _, calls = _setup(hass, mock_config_entry, room)
    for _ in range(3):
        await _cycle(coordinator)
    assert _fan(calls) == []


@pytest.mark.asyncio
async def test_missing_field_is_off(hass, mock_config_entry):
    room = {k: v for k, v in ROOM.items() if k != "fan_mode_control"}
    coordinator, _, _, calls = _setup(hass, mock_config_entry, room)
    await _cycle(coordinator)
    assert _fan(calls) == []


@pytest.mark.asyncio
async def test_absent_room_gets_active_mode_once(hass, mock_config_entry):
    coordinator, _, _, calls = _setup(hass, mock_config_entry, ROOM)
    for _ in range(4):
        await _cycle(coordinator)
    assert _fan(calls) == ["auto"]


@pytest.mark.asyncio
async def test_present_heating_room_follows_demand(hass, mock_config_entry):
    # 18 °C against 21 °C: 3 K demand -> active
    coordinator, readings, _, calls = _setup(hass, mock_config_entry, ROOM, presence="on")
    room = await _cycle(coordinator)
    assert room["mode"] == "heating"
    assert _fan(calls) == ["auto"]


@pytest.mark.asyncio
async def test_idle_present_room_is_quiet(hass, mock_config_entry):
    # warm room: no heating, demand far below 0.3 K
    coordinator, _, _, calls = _setup(hass, mock_config_entry, ROOM, temp="23.0", presence="on", ac_fan="auto")
    room = await _cycle(coordinator)
    assert room["mode"] == "idle"
    assert _fan(calls) == ["night"]


@pytest.mark.asyncio
@pytest.mark.parametrize("presence", ["unavailable", "unknown", "an", None])
async def test_broken_presence_sends_nothing(hass, mock_config_entry, presence):
    coordinator, _, _, calls = _setup(hass, mock_config_entry, ROOM, presence=presence)
    for _ in range(2):
        await _cycle(coordinator)
    assert _fan(calls) == []


@pytest.mark.asyncio
@pytest.mark.parametrize("temp", ["unavailable", "unknown", "warm"])
async def test_broken_temperature_sends_no_demand_mode(hass, mock_config_entry, temp):
    """No temperature: no fan mode from a made-up demand, and the cycle survives."""
    coordinator, _, _, calls = _setup(hass, mock_config_entry, ROOM, temp=temp, presence="on")
    await _cycle(coordinator)
    assert _fan(calls) == []


@pytest.mark.asyncio
async def test_device_gone_gets_no_command_and_cycle_survives(hass, mock_config_entry):
    coordinator, _, ac, calls = _setup(hass, mock_config_entry, ROOM)
    ac.state = "unavailable"
    await _cycle(coordinator)
    assert _fan(calls) == []


@pytest.mark.asyncio
async def test_device_without_fan_modes_is_left_alone(hass, mock_config_entry):
    devices = [*SAMPLE_ROOM["devices"], {k: v for k, v in AC_DEVICE.items() if k != "quiet_fan_mode"}]
    coordinator, _, _, calls = _setup(hass, mock_config_entry, {**ROOM, "devices": devices})
    await _cycle(coordinator)
    assert _fan(calls) == []


@pytest.mark.asyncio
async def test_shared_device_is_left_to_upstream_circulation(hass, mock_config_entry):
    """A unit several rooms use (#276) gets no fan mode from one room: its fan is upstream's circulation."""
    coordinator, _, _, calls = _setup(hass, mock_config_entry, ROOM)
    other = {**ROOM, "area_id": "kitchen_abc12345", "fan_mode_control": False}
    coordinator.hass.data[DOMAIN]["store"] = _make_store_mock({AREA: ROOM, "kitchen_abc12345": other})
    for _ in range(3):
        await _cycle(coordinator)
    assert coordinator._is_shared(AC)
    assert _fan(calls) == []
