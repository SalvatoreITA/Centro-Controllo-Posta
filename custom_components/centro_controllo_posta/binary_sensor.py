"""Binary sensor: posta presente (ex binary_sensor.posta) e fascia notifiche attiva."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, KEY_HAS_MAIL, KEY_WINDOW
from .entity import PostaEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([HasMailSensor(coordinator), WindowSensor(coordinator)])


class HasMailSensor(PostaEntity, BinarySensorEntity):
    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_HAS_MAIL, "binary_sensor")

    @property
    def is_on(self) -> bool:
        return self.coordinator.data["count"] > 0

    @property
    def icon(self) -> str:
        return "mdi:email-alert" if self.is_on else "mdi:email-outline"


class WindowSensor(PostaEntity, BinarySensorEntity):
    _attr_icon = "mdi:clock-check-outline"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_WINDOW, "binary_sensor")

    @property
    def is_on(self) -> bool:
        return self.coordinator.data["in_window"]
