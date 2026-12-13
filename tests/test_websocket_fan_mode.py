"""Fan-mode control (fork): rooms/save accepts and stores the room and device fields."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
import voluptuous as vol

from custom_components.roommind.const import DOMAIN
from custom_components.roommind.websocket_api import websocket_save_room

_save_room = websocket_save_room.__wrapped__
SCHEMA = websocket_save_room._ws_schema

AC = {"entity_id": "climate.ac", "type": "ac", "role": "auto", "active_fan_mode": "auto", "quiet_fan_mode": "night"}
FIELDS = {
    "fan_mode_control": True,
    "fan_presence_sensors": ["binary_sensor.wz"],
    "fan_absent_mode": "demand",
    "fan_quiet_on_arrival": True,
    "fan_demand_on": 0.4,
    "fan_demand_off": 0.3,
}


def _msg(**extra):
    return {"id": 1, "type": "roommind/rooms/save", "area_id": "living", **extra}


def test_schema_accepts_the_fields():
    out = SCHEMA(_msg(devices=[AC], **FIELDS))
    assert out["devices"][0]["active_fan_mode"] == "auto"
    assert out["fan_absent_mode"] == "demand"


def test_schema_leaves_unset_fields_unset():
    out = SCHEMA(_msg(devices=[{k: v for k, v in AC.items() if "fan" not in k}]))
    assert "active_fan_mode" not in out["devices"][0]
    assert "fan_mode_control" not in out


@pytest.mark.parametrize(
    "bad",
    [
        {"fan_absent_mode": "sometimes"},
        {"fan_demand_on": -1},
        {"fan_demand_off": 99},
        {"fan_demand_on": "viel"},
        {"fan_mode_control": "ja"},
        {"fan_presence_sensors": "binary_sensor.wz"},
    ],
)
def test_schema_rejects_broken_values(bad):
    with pytest.raises(vol.Invalid):
        SCHEMA(_msg(**bad))


@pytest.mark.asyncio
async def test_save_stores_and_keeps_the_fields(hass, store):
    hass.data[DOMAIN] = {"store": store}
    conn = MagicMock()
    await _save_room(hass, conn, SCHEMA(_msg(devices=[AC], **FIELDS)))
    room = store.get_room("living")
    for key, value in FIELDS.items():
        assert room[key] == value
    assert room["devices"][0]["quiet_fan_mode"] == "night"
    # a later save without the fields (the panel) keeps them
    await _save_room(hass, conn, SCHEMA(_msg(comfort_heat=21.0)))
    assert store.get_room("living")["fan_mode_control"] is True
