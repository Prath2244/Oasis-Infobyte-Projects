"""
smart_home.py
--------------
A simulated smart-home controller. There's no real hardware here -- this
models device state in memory so the voice-command pipeline (NLP ->
intent -> action -> spoken confirmation) can be demonstrated end-to-end.

EXTENSION POINT: to control real devices, replace the body of turn_on /
turn_off / set_thermostat with calls to a hub API, e.g.:
  - Philips Hue: https://developers.meethue.com/
  - Home Assistant REST API: https://developers.home-assistant.io/docs/api/rest/
  - SmartThings API: https://developer.smartthings.com/
Keep the same method signatures so the command handlers don't need to change.
"""

from __future__ import annotations

from typing import Dict, Union


class SmartHomeController:
    def __init__(self) -> None:
        self._devices: Dict[str, Union[bool, int]] = {
            "living room light": False,
            "bedroom light": False,
            "kitchen light": False,
            "fan": False,
            "thermostat": 72,
        }

    def known_devices(self):
        return list(self._devices.keys())

    def set_power(self, device: str, on: bool) -> str:
        device = device.strip().lower()
        if device == "thermostat":
            return "The thermostat doesn't have an on/off state -- try setting a temperature instead."
        if device not in self._devices:
            available = ", ".join(d for d in self._devices if d != "thermostat")
            return f"I don't recognize the device '{device}'. Known devices: {available}."
        self._devices[device] = on
        return f"Turned {'on' if on else 'off'} the {device}."

    def set_thermostat(self, degrees: int) -> str:
        if not (40 <= degrees <= 100):
            return "That temperature seems out of a safe/reasonable range (40-100°F)."
        self._devices["thermostat"] = degrees
        return f"Thermostat set to {degrees} degrees."

    def status(self) -> str:
        parts = []
        for device, state in self._devices.items():
            if device == "thermostat":
                parts.append(f"thermostat at {state} degrees")
            else:
                parts.append(f"{device} is {'on' if state else 'off'}")
        return "; ".join(parts)
