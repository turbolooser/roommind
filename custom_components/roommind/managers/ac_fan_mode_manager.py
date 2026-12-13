"""Fan mode of AC units: an active mode while the room needs output, a quiet one otherwise (fork).

Per room ``fan_mode_control`` turns it on (default off). Each AC device names the fan
mode for both cases (``active_fan_mode`` / ``quiet_fan_mode``); a device without both
is left alone.

The choice follows the room's demand: how far the room is from its target in the
direction it runs (heating: target - temperature, cooling: temperature - target). An
idle room has no demand and gets the quiet mode. Above ``fan_demand_on`` the active
mode is chosen, below ``fan_demand_off`` the quiet one, in between the last choice is
kept (hysteresis).

Presence comes from the room's own ``fan_presence_sensors``, never from
``occupancy_sensors``: those feed the thermal model (q_occupancy), and borrowing them
would change its prediction.

- no presence sensors: always the active mode
- somebody present: demand; with ``fan_quiet_on_arrival`` an arrival starts quiet
  (the hysteresis restarts from the quiet side, so only a demand above
  ``fan_demand_on`` keeps the active mode)
- nobody present: ``fan_absent_mode`` "active" (default) or "demand"
- every presence sensor unavailable/unknown/not on-off: nothing is changed

Nothing is changed either while the demand cannot be computed (no temperature or no
target): a fan mode is never derived from a made-up value.
"""

from __future__ import annotations

import math
from typing import Any

from ..const import MODE_COOLING, MODE_HEATING, MODE_IDLE

FAN_ACTIVE = "active"
FAN_QUIET = "quiet"

FAN_ABSENT_ACTIVE = "active"
FAN_ABSENT_DEMAND = "demand"
FAN_ABSENT_MODES = (FAN_ABSENT_ACTIVE, FAN_ABSENT_DEMAND)

DEFAULT_FAN_DEMAND_ON = 0.4
DEFAULT_FAN_DEMAND_OFF = 0.3
FAN_DEMAND_MIN = 0.0
FAN_DEMAND_MAX = 5.0

# Room fields saved through roommind/rooms/save
FAN_ROOM_FIELDS = (
    "fan_mode_control",
    "fan_presence_sensors",
    "fan_absent_mode",
    "fan_quiet_on_arrival",
    "fan_demand_on",
    "fan_demand_off",
)

PRESENT = "present"
ABSENT = "absent"
UNKNOWN = "unknown"


def _finite(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def fan_demand(
    mode: str,
    heat_target: float | None,
    cool_target: float | None,
    current_temp: float | None,
) -> float | None:
    """Kelvin the room still has to go in the direction it runs; -inf when idle, None when unknown."""
    if mode == MODE_IDLE:
        return -math.inf
    temp = _finite(current_temp)
    if temp is None:
        return None
    if mode == MODE_HEATING:
        target = _finite(heat_target)
        return None if target is None else target - temp
    if mode == MODE_COOLING:
        target = _finite(cool_target)
        return None if target is None else temp - target
    return None


def presence_of(states: list[Any]) -> str:
    """``PRESENT`` if a sensor is on, ``ABSENT`` if at least one reads off and none on, else ``UNKNOWN``."""
    seen_off = False
    for state in states:
        value = getattr(state, "state", None)
        if value == "on":
            return PRESENT
        if value == "off":
            seen_off = True
    return ABSENT if seen_off else UNKNOWN


def demand_choice(demand: float | None, last: str | None, on: float, off: float) -> str | None:
    """Hysteresis on the demand; None = no new choice (keep what the device has)."""
    if demand is None:
        return None
    if demand > on:
        return FAN_ACTIVE
    if demand < off:
        return FAN_QUIET
    return last


def room_fan_settings(room: dict) -> tuple[float, float]:
    """The room's on/off thresholds, falling back to the defaults for missing or broken values."""
    on = _finite(room.get("fan_demand_on"))
    off = _finite(room.get("fan_demand_off"))
    on = DEFAULT_FAN_DEMAND_ON if on is None else on
    off = DEFAULT_FAN_DEMAND_OFF if off is None else off
    if off > on:
        return DEFAULT_FAN_DEMAND_ON, DEFAULT_FAN_DEMAND_OFF
    return on, off


def device_fan_modes(device: dict) -> tuple[str, str] | None:
    """(active, quiet) fan mode of an AC device, or None when it is not configured."""
    if device.get("type") != "ac":
        return None
    active = device.get("active_fan_mode")
    quiet = device.get("quiet_fan_mode")
    if not isinstance(active, str) or not isinstance(quiet, str) or not active or not quiet:
        return None
    return active, quiet


class AcFanModeManager:
    """Remembers per room the last choice and whether somebody was present."""

    def __init__(self) -> None:
        self._last: dict[str, str] = {}
        self._present: dict[str, bool] = {}

    def last_choice(self, area_id: str) -> str | None:
        return self._last.get(area_id)

    def forget(self, area_id: str) -> None:
        self._last.pop(area_id, None)
        self._present.pop(area_id, None)

    def decide(self, area_id: str, room: dict, presence: str | None, demand: float | None) -> str | None:
        """The fan choice for the room (``FAN_ACTIVE``/``FAN_QUIET``) or None to change nothing.

        *presence* is None for a room without presence sensors.
        """
        if not room.get("fan_mode_control", False):
            self.forget(area_id)
            return None
        on, off = room_fan_settings(room)
        if presence is None:
            choice: str | None = FAN_ACTIVE
        elif presence == UNKNOWN:
            # Whether somebody is there is not known: neither choose nor note an arrival
            return None
        elif presence == PRESENT:
            arrived = self._present.get(area_id) is False and bool(room.get("fan_quiet_on_arrival", False))
            self._present[area_id] = True
            last = FAN_QUIET if arrived else self._last.get(area_id)
            choice = demand_choice(demand, last, on, off)
            if choice is None and arrived:
                # Arriving while the demand is unknown: the quiet mode, as on arrival with low demand
                choice = FAN_QUIET
        else:
            self._present[area_id] = False
            if room.get("fan_absent_mode", FAN_ABSENT_ACTIVE) == FAN_ABSENT_DEMAND:
                choice = demand_choice(demand, self._last.get(area_id), on, off)
            else:
                choice = FAN_ACTIVE
        if choice is not None:
            self._last[area_id] = choice
        return choice
