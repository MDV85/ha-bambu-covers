"""Настройка Bambu Covers через интерфейс."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import CONF_IMAGE, CONF_KEEP, CONF_TASK, DEFAULT_KEEP, DOMAIN

KEEP_SEL = selector.NumberSelector(
    selector.NumberSelectorConfig(min=1, max=500, step=1, mode=selector.NumberSelectorMode.BOX)
)


class BambuCoversFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            user_input[CONF_KEEP] = int(user_input[CONF_KEEP])
            return self.async_create_entry(title="Bambu Covers", data=user_input)
        schema = vol.Schema(
            {
                vol.Required(CONF_IMAGE): selector.EntitySelector(selector.EntitySelectorConfig(domain="image")),
                vol.Required(CONF_TASK): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor")),
                vol.Required(CONF_KEEP, default=DEFAULT_KEEP): KEEP_SEL,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(entry):
        return OptionsFlow()


class OptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data={CONF_KEEP: int(user_input[CONF_KEEP])})
        cur = self.config_entry.options.get(CONF_KEEP, self.config_entry.data.get(CONF_KEEP, DEFAULT_KEEP))
        return self.async_show_form(step_id="init", data_schema=vol.Schema({vol.Required(CONF_KEEP, default=cur): KEEP_SEL}))
