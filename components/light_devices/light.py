from homeassistant.components.light import LightEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
import aiohttp
import asyncio
import time

API_URL = "http://govee.proxy.url/devices"


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
):
    """Set up lights from config entry."""
    session = aiohttp.ClientSession()
    try:
        async with session.get(f"{API_URL}/list/") as resp:
            devices = await resp.json()
    except Exception as e:
        hass.logger.error("Failed to fetch device list: %s", e)
        return

    async_add_entities([MyApiLight(device, session) for device in devices], True)


class MyApiLight(LightEntity):
    """Representation of a light from the proxy API."""

    def __init__(self, device, session):
        self._name = device.get("deviceName", "Unknown Light")
        self._unique_id = device.get("device")
        self._sku = device.get("sku")
        self._session = session
        self._is_on = False
        self._last_update = 0

        self._attr_device_info = {
            "identifiers": {("my_lights", self._unique_id)},
            "name": self._name,
            "manufacturer": "MyAPI",
            "model": self._sku,
        }

    @property
    def name(self):
        return self._name

    @property
    def unique_id(self):
        return self._unique_id

    @property
    def is_on(self):
        return self._is_on

    async def async_turn_on(self, **kwargs):
        try:
            await self._session.post(
                f"{API_URL}/control/{self._sku}/{self._unique_id}/on"
            )
            self._is_on = True
        except Exception as e:
            self.hass.logger.error("Error turning on %s: %s", self._name, e)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs):
        try:
            await self._session.post(
                f"{API_URL}/control/{self._sku}/{self._unique_id}/off"
            )
            self._is_on = False
        except Exception as e:
            self.hass.logger.error("Error turning off %s: %s", self._name, e)
        self.async_write_ha_state()

    async def async_update(self):
        if time.time() - self._last_update < 300:
            return
        try:
            async with self._session.get(
                f"{API_URL}/state/{self._sku}/{self._unique_id}/"
            ) as resp:
                status = await resp.json()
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
        except Exception as e:
            self.hass.logger.error("Error updating %s: %s", self._name, e)
