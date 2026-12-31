"""Number: antirimbalzo aperture cassetta."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DEBOUNCE_MAX, DEBOUNCE_MIN, DOMAIN, KEY_DEBOUNCE
from .entity import PostaEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DebounceNumber(coordinator)])


class DebounceNumber(PostaEntity, NumberEntity):
    """Aperture ravvicinate entro N secondi contano come una sola consegna."""

    _attr_mode = NumberMode.BOX
    _attr_native_step = 5
    _attr_native_min_value = DEBOUNCE_MIN
    _attr_native_max_value = DEBOUNCE_MAX
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS
    _attr_icon = "mdi:timer-sand"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_DEBOUNCE, "number")

    @property
    def native_value(self) -> float:
        return float(self.coordinator.settings[self._key])

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_set_setting(self._key, int(value))
