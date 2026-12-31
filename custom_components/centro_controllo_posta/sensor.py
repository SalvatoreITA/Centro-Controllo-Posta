"""Sensori: stato cassetta, posta ricevuta oggi, totale, ultima consegna."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    KEY_COUNT,
    KEY_LAST,
    KEY_STATUS,
    KEY_TOTAL,
    STATUS_OPEN,
    STATUS_OPTIONS,
    VERSION,
)
from .coordinator import PostaCoordinator
from .entity import PostaEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    c: PostaCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([StatusSensor(c), CountSensor(c), TotalSensor(c), LastSensor(c)])


class StatusSensor(PostaEntity, SensorEntity):
    """Aperta / Chiusa — ex sensor.sensore_posta. Fa da 'ancora' per la card."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATUS_OPTIONS

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_STATUS, "sensor")

    @property
    def native_value(self) -> str:
        return self.coordinator.data["status"]

    @property
    def icon(self) -> str:
        if self.coordinator.data["status"] == STATUS_OPEN:
            return "mdi:mailbox-open-up"
        return "mdi:mailbox-up" if self.coordinator.data["count"] else "mdi:mailbox"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self.coordinator
        d = c.data
        return {
            "cassetta": c.box_name,
            "sensore_cassetta": c.mailbox,
            "camera": c.camera,
            "allarme": c.alarm,
            "sensori_presenza": c.presence,
            "posta_ricevuta": d["count"],
            "posta_totale": d["total"],
            "ultima_consegna": d["last_delivery"],
            "fascia_attiva": d["in_window"],
            "allarme_disinserito": d["alarm_disarmed"],
            "presenza": d["someone_home"],
            "voce_consentita": d["voice_allowed"],
            "versione": VERSION,
        }


class CountSensor(PostaEntity, SensorEntity):
    """Posta ricevuta oggi — ex counter.conta_posta."""

    _attr_icon = "mdi:email-multiple-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_COUNT, "sensor")

    @property
    def native_value(self) -> int:
        return self.coordinator.data["count"]


class TotalSensor(PostaEntity, SensorEntity):
    """Consegne totali da quando la cassetta è configurata."""

    _attr_icon = "mdi:counter"
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_TOTAL, "sensor")

    @property
    def native_value(self) -> int:
        return self.coordinator.data["total"]


class LastSensor(PostaEntity, SensorEntity):
    """Data/ora dell'ultima consegna."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:email-fast-outline"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, KEY_LAST, "sensor")

    @property
    def native_value(self) -> datetime | None:
        last = self.coordinator.data["last_delivery"]
        return dt_util.parse_datetime(last) if last else None
