"""Датчик со списком сохранённых обложек."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import files_of
from .const import DOMAIN, SIGNAL_UPDATE, URL_BASE


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([CoversSensor(hass, entry)])


class CoversSensor(SensorEntity):
    _attr_has_entity_name = False
    _attr_name = "Bambu Covers"
    _attr_icon = "mdi:image-multiple"
    _attr_native_unit_of_measurement = "шт."
    _unrecorded_attributes = frozenset({"covers", "latest"})

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_covers"

    def _idx(self) -> dict:
        return self.hass.data[DOMAIN].get(self._entry.entry_id, {}).get("index", {})

    @property
    def native_value(self) -> int:
        return len(files_of(self._idx()))

    @property
    def extra_state_attributes(self) -> dict:
        idx = self._idx()
        covers = {
            name: f"{URL_BASE}/{v['f']}?v={int(v.get('t', 0))}"
            for name, v in idx.items()
            if v.get("f")
        }
        latest = None
        valid = [(n, v) for n, v in idx.items() if v.get("f")]
        if valid:
            name, v = max(valid, key=lambda kv: kv[1].get("t", 0))
            latest = f"{URL_BASE}/{v['f']}?v={int(v.get('t', 0))}"
        return {"latest": latest, "covers": covers}

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_UPDATE.format(self._entry.entry_id), self._upd)
        )

    @callback
    def _upd(self) -> None:
        self.async_write_ha_state()
