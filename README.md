# RoomMind — turbolooser fork

[![Based on RoomMind](https://img.shields.io/badge/based%20on-snazzybean%2Froommind-orange.svg)](https://github.com/snazzybean/roommind)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.5%2B-blue.svg)](https://www.home-assistant.io/)
[![License](https://img.shields.io/github/license/turbolooser/roommind)](https://github.com/turbolooser/roommind/blob/main/LICENSE)
[![GitHub Release](https://img.shields.io/github/v/release/turbolooser/roommind)](https://github.com/turbolooser/roommind/releases/latest)
[![Auf Deutsch lesen](https://img.shields.io/badge/lesen-auf%20Deutsch-informational.svg)](https://github-com.translate.goog/turbolooser/roommind?_x_tr_sl=en&_x_tr_tl=de&_x_tr_hl=de)

**Intelligent room climate control for Home Assistant** — self-learning thermal model, proportional valve control, and a dedicated management panel.

This is a personal fork tuned for a **Daikin multisplit** (3 indoor heads on one outdoor compressor, controlled via [Faikin](https://github.com/revk/ESP32-Faikin) over MQTT).

---

## A big thank-you

This project is built entirely on the excellent work of **[snazzybean](https://github.com/snazzybean)** and the original **[RoomMind](https://github.com/snazzybean/roommind)** integration. All the hard parts — the EKF thermal model, the MPC optimizer, the panel, the solar-gain learning — are theirs. Hut ab und vielen Dank für ein wirklich durchdachtes Stück Software. 🙏

This fork only adds a layer of tuning on top, specifically for running several AC heads off a single inverter compressor. It is MIT-licensed, just like the original. If you found your way here, you almost certainly want the upstream project first.

**→ Full feature documentation, screenshots and how-it-works: see the [upstream README](https://github.com/snazzybean/roommind#readme).**

**Upstream base of this release:** fork `2.3.0.1` is built on upstream **`v2.3.0`** (commit [`2c029f4`](https://github.com/snazzybean/roommind/commit/2c029f4d)). Since 1.8.3 the fork version no longer encodes the upstream version — it had to rise above older fork tags — so the base is named here and in every release note.

---

## What this fork adds

Everything from upstream, plus the tunings below. Each is **opt-in or backwards-compatible** — with the new features at their defaults, behaviour is identical to upstream.

## Daikin Multisplit Tunings

A multisplit is one outdoor compressor feeding several indoor units. That creates problems a per-room controller normally ignores: short-cycling the shared compressor, heads fighting over heat-vs-cool, and an inverter that throttles itself behind its own deadband. These tunings address exactly that.

### 1. Compressor-group protection
Define a group of `climate.*` devices that share one outdoor unit. The group enforces anti-short-cycle timing and mode coherence.

- **Minimum run / off time** — default `20 min` / `10 min`. The compressor is never asked to stop or restart faster than this.
- **`enforce_uniform_mode`** — all heads in the group are kept in the same heat/cool mode (multisplit physics: the outdoor unit can only do one at a time).
- **Conflict resolution** — `outdoor_temp` decides heat vs cool when heads disagree.

### 2. Compressor demand control
Instead of bang-bang per head, RoomMind writes a single **compressor capacity limit (%)** to the Faikin demand-control select (`select.<unit>_demand_control`), aggregated from all active heads.

- `demand_min` / `demand_max` — default `30` / `95` %. `demand_max` is a pure safety ceiling.
- `demand_hysteresis` — `10` pts (don't re-apply small changes).
- `demand_min_hold_minutes` — `10 min` between genuine changes (anti-thrash).

### 3. Weather feedforward + Δ-trim
The demand baseline follows outdoor temperature, with a narrow symmetric trim on the summed temperature error of the active zones — reverse-engineered from a proven external controller.

- Feedforward curve (outdoor °C → base %): `>12 → 30`, `>8 → 35`, `>4 → 45`, `>0 → 55`, else `70`.
- Δ-trim range `−15 … +25` pts. Steady state ≈ base; mild peak ≈ 60.

### 4. Anti-ping-pong slew
An inverter cycling around setpoint would otherwise flap the demand cap every few minutes. Demand **rises immediately** (cover a real heat/cool need) but only **steps down** once the active zones have stayed satisfied (Σδ ≤ `0.3 K`) for `demand_down_hold_minutes` (default `5 min`, `0` = legacy immediate).

- A diagnostic sensor `sensor.roommind_demand_<group>_flaps` counts applied demand changes per rolling hour — near `0` when settled, high under a limit cycle.

### 5. PV-surplus boost (opt-in, off by default)
When the home produces solar surplus that would otherwise be exported cheap, lift the demand cap so the AC soaks the overflow into the building's thermal mass.

- `pv_surplus_sensor` — you feed one Watt value (built however your inverter/evcc/grid-meter setup likes).
- Engages after `≥ 1500 W` sustained for `≥ 30 min`; optional `pv_battery_soc_sensor` gates it (home battery keeps charge priority below `90 %`).
- Adds `+15` pts while cooling, `+10` pts while heating, on top of base+trim. Final `demand_max` clamp still rules.

### 6. AC inverter setpoint strategy
Per device, choose **proportional (offset)** or **direct** setpoints. In offset mode the setpoint is pushed below the cool target / above the heat target, scaled by MPC power demand, to force inverter capacity instead of fighting the unit's internal deadband.

- `ac_cool_offset_max` / `ac_heat_offset_max` — max K of offset at full power (default `2.0`).

### 7. Staged idle (setback → off), and setback for TRVs
Hard-off on an AC head kills air circulation and can lose IR/MQTT state. Idle now does a **setback first**, then escalates to full off only after `idle_off_after_minutes` of continuous setback. `0` (the default) disables the escalation, so the setback holds as long as the room stays idle; a value `> 0` turns the device off after that many minutes. This timer is independent of upstream's per-device `setback_auto_off` (since upstream v1.8.1, #255): a setback device without that option still goes off after `idle_off_after_minutes`, and with it the upstream release may end the setback earlier. While a device is held at its setback, the room card and hero (upstream 2.0, #509) show when it switches off; with staged idle that time comes from `idle_off_after_minutes`, and the earlier of both applies.

**Setback is a supported idle action for thermostats (TRVs) too**, not just climate devices. On a sluggish radiator, `low` (setpoint to device minimum) lets the radiator go cold; after reopening, heat takes minutes to arrive while the room keeps falling — measured at `+0.01 K/h` over 20 hours in one bathroom, i.e. standstill. Setback keeps the valve at `target − offset`, so the radiator stays lukewarm and responds immediately. `low` remains the default and the right choice for battery Zigbee TRVs with deep-sleep issues.

**The setback offset is configurable globally and per device.** The useful value follows the device type: an AC reacts in seconds (`2 K`, the upstream-compatible default), a radiator is sluggish (`1 K`, since `2 K` lets the room fall a full degree before heat returns). A room with both device types needs both at once, so the offset sits on the device, next to `idle_action`. Devices without their own value inherit the global setting — no migration, existing setups behave exactly as before. Since upstream v2.2.0 (#594) the per-device value is upstream's own **Distance from target** field; the fork's global setting is its default (shown as "Empty = …" in the device dialog), and a value stored by an older fork release under `idle_setback_offset` still applies until the field is set.

### 8. Lock an AC out of heating
`Min. outdoor temp for AC heating` accepts values above any heating weather (the fork raised upstream's cap of `5` to `30 °C`; upstream itself accepts up to `40 °C` since v2.2.0, #476). Upstream means it as a heat-pump efficiency guard — below that temperature an AC is too inefficient to bother. Everything else in the heat-source orchestrator is only a *preference*: `outdoor_threshold` and `primary_delta` shift which source is favoured, they never exclude one. This bound is the single hard switch, because `ac_disabled` drops ACs from both the primary and the secondary list.

Set it above any realistic heating weather (e.g. `20 °C`) and a heat-capable AC stays out of the heating plan for good — useful when the AC hangs in the wrong part of a split room, or simply should never heat. Cooling is unaffected: the orchestrator only runs for `MODE_HEATING`. Default stays `-15`, so behaviour is identical to upstream unless you raise it.

Known limit: the lockout needs a known outdoor temperature (`ac_disabled` is guarded by `outdoor_temp is not None`). With the sensor unavailable the orchestrator falls back to its delta heuristic and can still pick the AC — pinned in a test rather than silently changed, since altering it would affect every orchestrated room.

### 9. Outdoor gates
- `outdoor_cooling_min` (default `16 °C`) — never run the compressor for cooling below this averaged outdoor temperature (efficiency + condensation; open a window instead).
- `outdoor_heating_max` (default `22 °C`) — don't heat above this.

### 10. Configurable vacation action
Vacation can **turn heating off while cooling continues** — for a summer trip you protect the house from overheating without wasting energy on heat.

### 11. Window pause per mode
`Window pauses control`, next to the window sensors, decides *when* an open window stops the room: `Always` (the default, upstream behaviour), `Only when heating`, or `Only when cooling`. Upstream always pauses, which is right in winter and wrong for a room cooled with the terrace door deliberately open — there the only workaround was removing the sensors entirely, losing the pause for the heating season too.

Only the *control* pause is conditional. Model learning stays frozen whenever a window is physically open, in every mode: an open window skews the room's heat balance either way, and training on that data would corrupt the thermal model. The open/close delays are untouched — they decide when a window counts as open, this decides what happens once it does. An unrecognised value falls back to `Always`.

**Frost floor while the window is open** (since 2.0.1.2): during a window pause a heating device in setback goes down to `Window open: frost protection` (options dialog, default `7 °C`) instead of target − setback offset. With the plain setback a room that cools below it made the TRV open its valve again with the window still open. The floor never raises a lower setback, is clamped to the device's `min_temp`, leaves cooling untouched, and ends with the pause: once the window counts as closed, normal control resumes in the same cycle. `0` leaves it to upstream, which since v2.2.0 (#594) sends a setback device to its own minimum while a window is open.

### 12. Learned valve lead for direct valve control
Rooms whose TRV valve RoomMind drives directly (opening/closing degree entities, upstream #413) no longer hold the valve by the room reading alone. A radiator answers a valve move only after a dead time plus a lag, which a first-order room model cannot represent: one radiator room swung 17.5–19.3 °C at an 18 °C target every ~1.5 h, overshooting by up to 1.3 K, because the valve opened while the room still had ~9 min of falling ahead and stayed wide open until the reading reached the target, after which the room kept rising for another 7–15 min.

The fork adds a **learned lead** per room, with nothing to configure:

- **Lead time** — learned from the turning points: how long the room keeps falling after the valve opens and keeps rising after it closes (start 15 min, limits 5–45 min). The valve is driven by the reading expected one lead ahead (current reading plus its 15-min trend), so it closes early while the room rises and opens early while it falls.
- **Holding trim** — an integral correction of the model's holding power: a room that ends above its target gets less heat next time, one below gets more. It does not integrate into a fully open or shut valve, and not while the room sits far above its target (sun).
- **More opening when the room does not answer** (since 2.0.1.3) — below the target with a flat or falling trend, once the valve has held its opening for one lead the radiator's dead time is over and the throttle is not needed: the valve opens 10 % further, keeps that step through the next lead, and repeats up to 100 %. A rising trend keeps the lead throttle. A jump straight to 100 % overshot the closed-loop test by 0.5–0.7 K; the steps stay within +0.25 K.

- **Band from the learned heating power** — the proportional band widens with `Q_heat × lead`, so a strong radiator in a small room opens gently, while a radiator that barely keeps up keeps the upstream 1 K band.

Lead, trim and the number of turning points are **saved with the thermal data** (every ~15 min) and survive restarts. They are relearned after a thermal reset, or when three turning points in a row miss the learned lead by more than half on the same side (radiator, sensor or room changed). The live values are in the diagnostics under `valve_lead`. In a closed-loop test fitted to that room, the reading-driven valve overshot by 0.7 K with a 1.2 K span; with the lead it stays within +0.1 K and a 0.2 K span. Setpoint TRVs and AC heating are unchanged.

### 13. Panel fixes
Measured values show **two decimals** everywhere in the panel: room temperature and humidity (cards and hero), sensor and device readings, outdoor temperature and the chart tooltip. A 0.01 K sensor no longer looks like it jumps in 0.1 K steps. Targets (comfort/eco, 0.5 steps) keep one decimal.

HA 2026.5 removed `ha-textfield`; this fork registers the polyfill reliably even when `ha-entity-picker` was preloaded, so the panel's input fields always render (no more "fields missing until F5").

The panel's `js_url` also carries a `?v=<version>` cache buster (upstream adopted the same since `v2.0.1`; the fork keeps its extra tests). Before, the URL was identical across releases, so the Home Assistant Companion app's WebView keeps serving its cached bundle after an update — new panel features stay invisible until the user clears the app cache by hand (a desktop Ctrl+Shift+R does not reach it). With the version in the URL, browsers and the app fetch the new bundle on their own.

### 14. Adjustable +/- step, exact entry on the dashboard card
**Settings → General → Step of the + / − buttons** chooses `0.1`, `0.5` (default, as upstream) or `1 °C` per press (Fahrenheit: `0.2`, `1`, `2 °F`). It applies to the comfort/eco targets in the room panel, the schedule block temperatures and the dashboard card. Stored as the global setting `target_temp_step`; `roommind/rooms/list` hands it to the card.

The dashboard card's temperature steppers also take **typed values** like the panel (upstream #532, on the card itself since upstream v2.2.0; the fork feeds its step into it): tap the number, type `21,7` (comma or point), Enter or leave the field. Out-of-range or mistyped entries are rejected and the stored value returns; Escape resets the entry.

---

### 15. Fan mode by demand and presence (since 2.2.0.2)
An AC head can run a **quiet fan mode** (e.g. Faikin `night`) while the room needs little output and an **active** one (`auto`) while it needs more. Off by default; nothing is sent until a room turns it on. Configured through `roommind/rooms/save` (no panel fields yet):

- per AC device: `active_fan_mode`, `quiet_fan_mode` (a device without both is left alone)
- per room: `fan_mode_control` (on/off), `fan_presence_sensors` (own list, **not** `occupancy_sensors`, which feed the thermal model), `fan_absent_mode` (`active` = always active while nobody is there, `demand` = demand also then), `fan_quiet_on_arrival` (an arrival starts quiet), `fan_demand_on` / `fan_demand_off` (default `0.4` / `0.3` K)

Demand is how far the room is from its target in the direction it runs; an idle room is quiet. Above `fan_demand_on` active, below `fan_demand_off` quiet, in between the last choice stays. A room without presence sensors is always active. All presence sensors unavailable, or no temperature/target: nothing is changed. The command goes through RoomMind's command funnel: a unit that already shows the mode gets nothing, and one that does not report it (a Faikin shows `auto` while off) gets the same mode again only after 30 min. A unit several rooms share (upstream's shared devices, `v2.3.0`) is left alone: its fan belongs to upstream's circulation (since 2.3.0.1).

This replaces the earlier companion HA automation for night/auto.

---

### 16. TRVs on/off (since 2.2.1.2, opt-in)

Global setting `trv_on_off` (default `false`, only via `roommind/settings/save`). A room whose only heater is its setpoint TRVs heats at full power or not at all: while it heats, every TRV gets the boost setpoint (`max_temp` minus one step), never `current + power_fraction × (boost − current)`, which a TRV turns into a part-open valve. The power is 100 % everywhere — setpoint, `heating_power`, model training. Rooms whose AC may heat keep upstream's proportional power. Combine with `idle_action: off` for a pure open/closed valve.

## Installation (this fork via HACS)

[![Open your Home Assistant instance and open this repository inside HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=turbolooser&repository=roommind&category=integration)

1. HACS → ⋮ → **Custom repositories**
2. Add `https://github.com/turbolooser/roommind`, category **Integration**
3. Install **RoomMind**, then restart Home Assistant
4. **Settings → Devices & Services → Add Integration → RoomMind**

> Tracking this fork means HACS updates come from here, not from upstream. To pull upstream improvements, merge them into the fork and cut a new release.

---

## Credits

- Original integration & all core engineering: **[snazzybean/roommind](https://github.com/snazzybean/roommind)** (MIT)
- Daikin head control bridge: **[Faikin](https://github.com/revk/ESP32-Faikin)** by RevK
- This fork: [turbolooser](https://github.com/turbolooser) — multisplit tuning only

If you like RoomMind, please support the original author, not this fork. Danke! 🙂
