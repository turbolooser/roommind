"""Fan-mode control (fork): every branch of the HA automation it replaces, and broken inputs.

The automation (Klima_RM_10_Fan_NightAuto, read 13.12.2026) set the Faikin fan modes:
WZ night on arrival, else demand hysteresis 0.4 / 0.3 K; DG auto while nobody is
present, else hysteresis; EZ always auto (no presence sensor). Idle = night.
"""

from __future__ import annotations

import math
from types import SimpleNamespace

import pytest

from custom_components.roommind.const import MODE_COOLING, MODE_HEATING, MODE_IDLE
from custom_components.roommind.managers.ac_fan_mode_manager import (
    ABSENT,
    FAN_ACTIVE,
    FAN_QUIET,
    PRESENT,
    UNKNOWN,
    AcFanModeManager,
    device_fan_modes,
    fan_demand,
    presence_of,
    room_fan_settings,
)

WZ = {
    "fan_mode_control": True,
    "fan_presence_sensors": ["binary_sensor.wz"],
    "fan_absent_mode": "demand",
    "fan_quiet_on_arrival": True,
}
DG = {
    "fan_mode_control": True,
    "fan_presence_sensors": ["binary_sensor.a", "binary_sensor.b", "binary_sensor.c"],
    "fan_absent_mode": "active",
}
EZ = {"fan_mode_control": True}


def _s(value):
    return SimpleNamespace(state=value, attributes={})


# --- demand ---------------------------------------------------------------


def test_demand_heating_cooling_idle():
    assert fan_demand(MODE_HEATING, 21.0, None, 20.5) == pytest.approx(0.5)
    assert fan_demand(MODE_COOLING, None, 24.0, 24.6) == pytest.approx(0.6)
    assert fan_demand(MODE_IDLE, None, None, None) == -math.inf


@pytest.mark.parametrize("temp", [None, float("nan"), float("inf"), "20.0", True])
def test_demand_unknown_temperature_is_none(temp):
    assert fan_demand(MODE_HEATING, 21.0, None, temp) is None


@pytest.mark.parametrize("target", [None, float("nan"), "21"])
def test_demand_unknown_target_is_none(target):
    assert fan_demand(MODE_HEATING, target, None, 20.0) is None
    assert fan_demand(MODE_COOLING, None, target, 25.0) is None


def test_demand_unknown_mode_is_none():
    assert fan_demand("off", 21.0, 24.0, 20.0) is None


# --- presence -------------------------------------------------------------


def test_presence_any_on_wins():
    assert presence_of([_s("off"), _s("unavailable"), _s("on")]) == PRESENT


def test_presence_off_with_dead_sensors_is_absent():
    assert presence_of([_s("off"), _s("unavailable"), None]) == ABSENT


@pytest.mark.parametrize("states", [[], [None], [_s("unavailable")], [_s("unknown"), _s("42"), _s("")]])
def test_presence_without_a_reading_is_unknown(states):
    assert presence_of(states) == UNKNOWN


# --- thresholds and devices -------------------------------------------------


def test_thresholds_default_and_broken():
    assert room_fan_settings({}) == (0.4, 0.3)
    assert room_fan_settings({"fan_demand_on": 1.0, "fan_demand_off": 0.5}) == (1.0, 0.5)
    assert room_fan_settings({"fan_demand_on": "x", "fan_demand_off": float("nan")}) == (0.4, 0.3)
    # off above on would flap: the defaults apply
    assert room_fan_settings({"fan_demand_on": 0.2, "fan_demand_off": 0.5}) == (0.4, 0.3)


def test_device_fan_modes():
    assert device_fan_modes({"type": "ac", "active_fan_mode": "auto", "quiet_fan_mode": "night"}) == ("auto", "night")
    assert device_fan_modes({"type": "ac", "active_fan_mode": "auto"}) is None
    assert device_fan_modes({"type": "ac", "active_fan_mode": "auto", "quiet_fan_mode": ""}) is None
    assert device_fan_modes({"type": "ac", "active_fan_mode": 1, "quiet_fan_mode": "night"}) is None
    assert device_fan_modes({"type": "trv", "active_fan_mode": "auto", "quiet_fan_mode": "night"}) is None


# --- feature off ------------------------------------------------------------


def test_feature_off_by_default_changes_nothing():
    m = AcFanModeManager()
    assert m.decide("r", {}, None, 5.0) is None
    assert m.decide("r", {"fan_mode_control": False}, PRESENT, 5.0) is None


def test_switching_off_forgets_the_state():
    m = AcFanModeManager()
    assert m.decide("r", WZ, PRESENT, 1.0) == FAN_ACTIVE
    assert m.decide("r", {**WZ, "fan_mode_control": False}, PRESENT, 1.0) is None
    assert m.last_choice("r") is None


# --- EZ: no presence sensor ------------------------------------------------


@pytest.mark.parametrize("demand", [None, -math.inf, 0.0, 0.35, 2.0])
def test_ez_without_sensor_is_always_active(demand):
    assert AcFanModeManager().decide("ez", EZ, None, demand) == FAN_ACTIVE


# --- WZ: demand everywhere, quiet on arrival --------------------------------


def test_wz_hysteresis():
    m = AcFanModeManager()
    assert m.decide("wz", WZ, ABSENT, 0.35) is None  # band, nothing known yet: keep the device
    assert m.decide("wz", WZ, ABSENT, 0.41) == FAN_ACTIVE
    assert m.decide("wz", WZ, ABSENT, 0.35) == FAN_ACTIVE  # band keeps
    assert m.decide("wz", WZ, ABSENT, 0.29) == FAN_QUIET
    assert m.decide("wz", WZ, ABSENT, 0.4) == FAN_QUIET  # exactly 0.4 is not above
    assert m.decide("wz", WZ, ABSENT, 0.3) == FAN_QUIET  # exactly 0.3 is not below: band keeps


def test_wz_idle_is_quiet():
    m = AcFanModeManager()
    assert m.decide("wz", WZ, ABSENT, fan_demand(MODE_IDLE, None, None, None)) == FAN_QUIET
    assert m.decide("wz", WZ, PRESENT, fan_demand(MODE_IDLE, None, None, None)) == FAN_QUIET


def test_wz_arrival_starts_quiet():
    m = AcFanModeManager()
    assert m.decide("wz", WZ, ABSENT, 0.5) == FAN_ACTIVE
    # arrival inside the band: quiet (the automation's immediate night)
    assert m.decide("wz", WZ, PRESENT, 0.35) == FAN_QUIET
    # stays quiet in the band, active again only above 0.4
    assert m.decide("wz", WZ, PRESENT, 0.39) == FAN_QUIET
    assert m.decide("wz", WZ, PRESENT, 0.45) == FAN_ACTIVE
    # still present: no new arrival, the band keeps active
    assert m.decide("wz", WZ, PRESENT, 0.35) == FAN_ACTIVE


def test_wz_arrival_with_high_demand_stays_active():
    """The automation set night and five minutes later auto again; RoomMind skips that blip."""
    m = AcFanModeManager()
    m.decide("wz", WZ, ABSENT, 0.5)
    assert m.decide("wz", WZ, PRESENT, 0.6) == FAN_ACTIVE


def test_wz_arrival_with_unknown_demand_is_quiet():
    m = AcFanModeManager()
    m.decide("wz", WZ, ABSENT, 0.5)
    assert m.decide("wz", WZ, PRESENT, None) == FAN_QUIET


def test_wz_present_since_start_is_no_arrival():
    """After a restart presence already on is not an arrival (the automation saw no edge either)."""
    m = AcFanModeManager()
    assert m.decide("wz", WZ, PRESENT, 0.35) is None


def test_wz_unknown_demand_keeps():
    m = AcFanModeManager()
    m.decide("wz", WZ, ABSENT, 0.5)
    assert m.decide("wz", WZ, ABSENT, None) is None
    assert m.last_choice("wz") == FAN_ACTIVE


# --- DG: active while absent, demand while present ---------------------------


def test_dg_absent_is_active_whatever_the_demand():
    m = AcFanModeManager()
    for demand in (None, -math.inf, 0.0, 0.35, 3.0):
        assert m.decide("dg", DG, ABSENT, demand) == FAN_ACTIVE


def test_dg_present_follows_the_hysteresis_without_arrival_reset():
    m = AcFanModeManager()
    assert m.decide("dg", DG, ABSENT, 0.35) == FAN_ACTIVE
    # arrival inside the band keeps active (the automation's dg_ziel "keep")
    assert m.decide("dg", DG, PRESENT, 0.35) == FAN_ACTIVE
    assert m.decide("dg", DG, PRESENT, 0.2) == FAN_QUIET
    assert m.decide("dg", DG, PRESENT, 0.35) == FAN_QUIET
    assert m.decide("dg", DG, PRESENT, 0.5) == FAN_ACTIVE
    assert m.decide("dg", DG, PRESENT, fan_demand(MODE_IDLE, None, None, None)) == FAN_QUIET


def test_dg_present_unknown_demand_keeps():
    m = AcFanModeManager()
    m.decide("dg", DG, PRESENT, 0.1)
    assert m.decide("dg", DG, PRESENT, None) is None
    assert m.last_choice("dg") == FAN_QUIET


# --- presence unknown ---------------------------------------------------------


def test_unknown_presence_changes_nothing_and_is_no_arrival():
    m = AcFanModeManager()
    m.decide("wz", WZ, ABSENT, 0.5)
    assert m.decide("wz", WZ, UNKNOWN, 0.1) is None
    assert m.decide("dg", DG, UNKNOWN, 0.1) is None
    # after the dropout the room was absent before: present now is an arrival
    assert m.decide("wz", WZ, PRESENT, 0.35) == FAN_QUIET


def test_rooms_are_independent():
    m = AcFanModeManager()
    m.decide("wz", WZ, ABSENT, 0.5)
    m.decide("dg", DG, PRESENT, 0.1)
    assert m.last_choice("wz") == FAN_ACTIVE
    assert m.last_choice("dg") == FAN_QUIET
