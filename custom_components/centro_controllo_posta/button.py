"""Button: azzera la posta del giorno (ex script.reset_posta)."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, KEY_BTN_RESET
from .entity import PostaEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ResetButton(coordinator)])


class ResetButton(PostaEntity, ButtonEntity):
    _attr_icon = "mdi:email-remove-outline"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_BTN_RESET, "button")

    async def async_press(self) -> None:
        await self.coordinator.async_reset()
