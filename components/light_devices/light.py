from homeassistant.components.light import LightEntity
from homeassistant.const import CONF_NAME
import requests
import time

API_URL = "http://govee.proxy.url/devices"  # replace with your real URL


def setup_platform(hass, config, add_entities, discovery_info=None):
    # Fetch devices from your API
    devices = requests.get(f"{API_URL}/list/").json()

    lights = [MyApiLight(device) for device in devices]
    add_entities(lights, True)


class MyApiLight(LightEntity):
    def __init__(self, device):
        self._attr_name = device.get("deviceName", "Unknown Light")
        self._attr_unique_id = device.get("device")
        self._sku = device.get("sku")
        self._is_on = False
        self._last_update = 0

        self._device_info = {
            "identifiers": {("my_lights", self._attr_unique_id)},
            "name": self._attr_name,
            "manufacturer": "MyAPI",
            "model": self._sku,
        }

    @property
    def is_on(self):
        return self._is_on

    def turn_on(self, **kwargs):
        # Example: POST to API to turn on light
        requests.post(f"{API_URL}/control/{self._sku}/{self._attr_unique_id}/on")
        self._is_on = True

    def turn_off(self, **kwargs):
        # Example: POST to API to turn off light
        requests.post(f"{API_URL}/control/{self._sku}/{self._attr_unique_id}/off")
        self._is_on = False

    def update(self):
        # Poll current state from the API
        if time.time() - self._last_update < 300:
            return

        status = requests.get(
            f"{API_URL}/state/{self._sku}/{self._attr_unique_id}/"
        ).json()
        caps = status.get("payload", {}).get("capabilities", [])
        power_state = next(
            (
                cap["state"]["value"]
                for cap in caps
                if cap.get("instance") == "powerSwitch"
            ),
            0,
        )

        self._is_on = bool(power_state)
        self._last_update = time.time()
