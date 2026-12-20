"""Настройка Bambu Covers через интерфейс."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import CONF_IMAGE, CONF_KEEP, CONF_TASK, CONF_WEIGHT, DEFAULT_KEEP, DOMAIN

KEEP_SEL = selector.NumberSelector(
    selector.NumberSelectorConfig(min=1, max=500, step=1, mode=selector.NumberSelectorMode.BOX)
)


def _schema(image=None, task=None, weight=None, keep=DEFAULT_KEEP):
    """Схема формы с подставленными значениями по умолчанию."""

    def ent(key, default, dom, req=True):
        mk = vol.Required if req else vol.Optional
        k = mk(key, description={"suggested_value": default}) if default else mk(key)
        return k, selector.EntitySelector(selector.EntitySelectorConfig(domain=dom))

    return vol.Schema(
        dict(
            [
                ent(CONF_IMAGE, image, "image"),
                ent(CONF_TASK, task, "sensor"),
                ent(CONF_WEIGHT, weight, "sensor", False),
                (vol.Required(CONF_KEEP, default=keep), KEEP_SEL),
            ]
        )
    )


class BambuCoversFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            user_input[CONF_KEEP] = int(user_input[CONF_KEEP])
            return self.async_create_entry(title="Bambu Covers", data=user_input)
        img = next((e for e in self.hass.states.async_entity_ids("image") if e.endswith("_cover_image")), None)
        task = weight = None
        if img:
            base = img[len("image."): -len("_cover_image")]
            if self.hass.states.get(f"sensor.{base}_task_name"):
                task = f"sensor.{base}_task_name"
            if self.hass.states.get(f"sensor.{base}_print_weight"):
                weight = f"sensor.{base}_print_weight"
        return self.async_show_form(step_id="user", data_schema=_schema(img, task, weight))

    async def async_step_reconfigure(self, user_input=None):
        """Поменять выбранные сущности, не удаляя интеграцию."""
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            user_input[CONF_KEEP] = int(user_input[CONF_KEEP])
            return self.async_update_reload_and_abort(entry, data=user_input)
        d = entry.data
        schema = _schema(
            d.get(CONF_IMAGE),
            d.get(CONF_TASK),
            d.get(CONF_WEIGHT),
            int(entry.options.get(CONF_KEEP, d.get(CONF_KEEP, DEFAULT_KEEP))),
        )
        return self.async_show_form(step_id="reconfigure", data_schema=schema)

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
