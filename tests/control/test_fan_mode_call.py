"""set_fan_mode through MPCController._call (fork fan-mode control).

Before, the only set_fan_mode (idle fan_only) bypassed the command funnel: without the
redundancy check a fan mode would go out over MQTT every cycle.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from custom_components.roommind.const import COMMAND_CACHE_REASSERT_SECONDS
from custom_components.roommind.control import mpc_controller
from custom_components.roommind.control.mpc_controller import (
    _CALL_CONFIRMED,
    _CALL_FAILED,
    _CALL_SENT,
    _CALL_SKIPPED,
    MPCController,
    clear_command_cache,
)
from custom_components.roommind.control.thermal_model import RoomModelManager

from .conftest import build_hass, make_room

AC = "climate.faikin"
MODES = ["auto", "night", "low", "lowMedium", "medium", "mediumHigh", "high"]


def _ctrl(hass):
    room = make_room(thermostats=[], acs=[AC])
    return MPCController(
        hass, room, model_manager=RoomModelManager(), outdoor_temp=5.0, settings={}, has_external_sensor=True
    )


def _state(state="heat", fan_mode="auto", fan_modes=MODES):
    return SimpleNamespace(state=state, attributes={"fan_mode": fan_mode, "fan_modes": fan_modes})


def _fan_calls(hass):
    return [c.args for c in hass.services.async_call.call_args_list if c.args[1] == "set_fan_mode"]


@pytest.fixture(autouse=True)
def _clean():
    clear_command_cache()
    mpc_controller.command_backoff.clear()
    yield
    clear_command_cache()
    mpc_controller.command_backoff.clear()


@pytest.mark.asyncio
async def test_sends_once_and_then_trusts_the_device():
    hass = build_hass()
    st = _state(fan_mode="auto")
    hass.states.get = MagicMock(return_value=st)
    ctrl = _ctrl(hass)
    assert await ctrl.async_set_fan_mode(AC, "night") == _CALL_SENT
    st.attributes["fan_mode"] = "night"
    for _ in range(5):
        assert await ctrl.async_set_fan_mode(AC, "night") == _CALL_CONFIRMED
    assert _fan_calls(hass) == [("climate", "set_fan_mode", {"entity_id": AC, "fan_mode": "night"})]


@pytest.mark.asyncio
async def test_device_already_in_mode_gets_nothing():
    hass = build_hass()
    hass.states.get = MagicMock(return_value=_state(fan_mode="auto"))
    assert await _ctrl(hass).async_set_fan_mode(AC, "auto") == _CALL_CONFIRMED
    assert _fan_calls(hass) == []


@pytest.mark.asyncio
async def test_unit_that_does_not_show_the_mode_is_not_written_every_cycle():
    """A Faikin while off keeps showing "auto": one send, then again only after the reassert time."""
    hass = build_hass()
    hass.states.get = MagicMock(return_value=_state(state="off", fan_mode="auto"))
    ctrl = _ctrl(hass)
    t = [1000.0]
    with patch.object(mpc_controller, "_now", lambda: t[0]):
        assert await ctrl.async_set_fan_mode(AC, "night") == _CALL_SENT
        for _ in range(20):
            t[0] += 30
            assert await ctrl.async_set_fan_mode(AC, "night") == _CALL_SKIPPED
        assert len(_fan_calls(hass)) == 1
        t[0] = 1000.0 + COMMAND_CACHE_REASSERT_SECONDS
        assert await ctrl.async_set_fan_mode(AC, "night") == _CALL_SENT
    assert len(_fan_calls(hass)) == 2


@pytest.mark.asyncio
async def test_a_new_mode_goes_out_at_once():
    hass = build_hass()
    hass.states.get = MagicMock(return_value=_state(state="off", fan_mode="auto"))
    ctrl = _ctrl(hass)
    await ctrl.async_set_fan_mode(AC, "night")
    assert await ctrl.async_set_fan_mode(AC, "low") == _CALL_SENT
    assert [c[2]["fan_mode"] for c in _fan_calls(hass)] == ["night", "low"]


@pytest.mark.asyncio
async def test_device_spelling_is_used():
    hass = build_hass()
    hass.states.get = MagicMock(return_value=_state(fan_mode="auto"))
    await _ctrl(hass).async_set_fan_mode(AC, "low_medium")
    assert _fan_calls(hass)[0][2]["fan_mode"] == "lowMedium"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "state",
    [
        None,
        SimpleNamespace(state="unavailable", attributes={}),
        SimpleNamespace(state="unknown", attributes={"fan_modes": MODES}),
        _state(fan_modes=None),
        _state(fan_modes="auto,night"),
        _state(fan_modes=["auto", "low"]),
    ],
)
async def test_gone_or_unsupported_device_gets_no_command(state):
    hass = build_hass()
    hass.states.get = MagicMock(return_value=state)
    assert await _ctrl(hass).async_set_fan_mode(AC, "night") == _CALL_SKIPPED
    assert _fan_calls(hass) == []


@pytest.mark.asyncio
async def test_failed_send_waits_for_the_backoff_and_does_not_raise():
    hass = build_hass()
    hass.states.get = MagicMock(return_value=_state(fan_mode="auto"))
    hass.services.async_call.side_effect = RuntimeError("mqtt down")
    ctrl = _ctrl(hass)
    assert await ctrl.async_set_fan_mode(AC, "night") == _CALL_FAILED
    assert await ctrl.async_set_fan_mode(AC, "night") == _CALL_FAILED
    assert len(_fan_calls(hass)) == 1


@pytest.mark.asyncio
async def test_fan_send_leaves_the_setpoint_cache_alone():
    """A fan mode must not make RoomMind resend or forget the setpoint it holds."""
    hass = build_hass()
    hass.states.get = MagicMock(return_value=_state(fan_mode="auto"))
    mpc_controller._remember_command(AC, "set_temperature", {"entity_id": AC, "temperature": 21.0})
    await _ctrl(hass).async_set_fan_mode(AC, "night")
    assert mpc_controller._last_commands[AC]["service"] == "set_temperature"
    assert mpc_controller._cached_command(AC, "set_temperature")["temperature"] == 21.0
