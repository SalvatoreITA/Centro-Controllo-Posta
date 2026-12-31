"""Time: fascia oraria notifiche e orario di reset."""

from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, KEY_END, KEY_RESET_TIME, KEY_START
from .coordinator import _parse_time
from .entity import PostaEntity

_ICONS = {
    KEY_START: "mdi:clock-start",
    KEY_END: "mdi:clock-end",
    KEY_RESET_TIME: "mdi:restore-clock",
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(PostaTime(coordinator, key) for key in _ICONS)


class PostaTime(PostaEntity, TimeEntity):
    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key, "time")
        self._attr_icon = _ICONS[key]
        if key == KEY_RESET_TIME:
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def native_value(self) -> time:
        return _parse_time(self.coordinator.settings[self._key])

    async def async_set_value(self, value: time) -> None:
        await self.coordinator.async_set_setting(self._key, value.strftime("%H:%M:00"))
