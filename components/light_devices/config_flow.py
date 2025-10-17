import voluptuous as vol
from homeassistant import config_entries

DOMAIN = "light_devices"


class MyLightsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for My Lights."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        if user_input is not None:
            return self.async_create_entry(title="Light devices via Proxy", data={})

        # Empty form; no user inputs needed.
        schema = vol.Schema({})
        return self.async_show_form(step_id="user", data_schema=schema)
