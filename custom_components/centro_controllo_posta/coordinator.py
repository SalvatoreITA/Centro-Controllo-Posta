"""Coordinator del Centro Controllo Posta.

Sulla falsariga di Batterie/Elettrodomestici/Luci: un coordinator per ogni
cassetta tiene tutta la logica del vecchio package (conteggio aperture, reset
giornaliero, fascia oraria, condizioni allarme/presenza) e PERSISTE su Store
impostazioni e contatori. Le notifiche partono dal blueprint tramite evento.
"""

from __future__ import annotations

import logging
from datetime import date, datetime, time, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify

from .const import (
    CONF_ALARM,
    CONF_CAMERA,
    CONF_MAILBOX,
    CONF_NAME,
    CONF_PRESENCE,
    DEFAULT_SETTINGS,
    DOMAIN,
    EVENT_NAME,
    KEY_DEBOUNCE,
    KEY_END,
    KEY_NOTIFY_ALEXA,
    KEY_NOTIFY_GOOGLE,
    KEY_NOTIFY_PUSH,
    KEY_RESET_TIME,
    KEY_SNAP,
    KEY_START,
    MSG_PHOTO,
    MSG_PUSH,
    MSG_VOICE,
    STATUS_CLOSED,
    STATUS_OPEN,
    STATUS_UNAVAILABLE,
    TITLE,
)

_LOGGER = logging.getLogger(__name__)


def _parse_time(value: str) -> time:
    """'HH:MM[:SS]' -> time."""
    parts = [int(p) for p in str(value).split(":")]
    while len(parts) < 3:
        parts.append(0)
    return time(parts[0], parts[1], parts[2])


class PostaCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Gestisce una singola cassetta della posta."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, store: Store) -> None:
        """Inizializza il coordinator."""
        super().__init__(hass, _LOGGER, name=f"{DOMAIN}_{entry.entry_id}")
        cfg = {**entry.data, **entry.options}
        self.entry_id = entry.entry_id
        self.box_name: str = cfg[CONF_NAME]
        self.slug: str = slugify(cfg[CONF_NAME])
        self.mailbox: str = cfg[CONF_MAILBOX]
        self.camera: str | None = cfg.get(CONF_CAMERA) or None
        self.alarm: str | None = cfg.get(CONF_ALARM) or None
        self.presence: list[str] = list(cfg.get(CONF_PRESENCE) or [])

        self._store = store
        self.settings: dict[str, Any] = dict(DEFAULT_SETTINGS)
        self.count: int = 0
        self.total: int = 0
        self.last_delivery: str | None = None
        self.postal_day: str | None = None

        self._unsubs: list[CALLBACK_TYPE] = []

    # ------------------------------------------------------------------ #
    # Setup / teardown
    # ------------------------------------------------------------------ #
    async def async_setup(self) -> None:
        """Carica lo Store e registra i listener."""
        stored = await self._store.async_load() or {}
        for key, value in (stored.get("settings") or {}).items():
            if key in DEFAULT_SETTINGS:
                self.settings[key] = value
        self.count = int(stored.get("conteggio", 0))
        self.total = int(stored.get("totale", 0))
        self.last_delivery = stored.get("ultima_consegna")
        self.postal_day = stored.get("giorno_postale")

        # Se HA era spento all'orario di reset, azzera comunque al riavvio
        if self.postal_day != self._current_postal_day():
            self.count = 0
            self.postal_day = self._current_postal_day()
            self._save()

        self._unsubs.append(
            async_track_state_change_event(self.hass, [self.mailbox], self._on_mailbox)
        )
        watched = [e for e in [self.alarm, *self.presence] if e]
        if watched:
            self._unsubs.append(
                async_track_state_change_event(self.hass, watched, self._on_other)
            )
        self._unsubs.append(
            async_track_time_change(self.hass, self._on_minute, second=0)
        )
        self._publish()

    async def async_shutdown(self) -> None:
        """Rimuove i listener e salva subito."""
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        await self._store.async_save(self._data_to_save())
        await super().async_shutdown()

    async def _async_update_data(self) -> dict[str, Any]:
        """Nessun polling: lo stato è guidato dagli eventi."""
        return self._build()

    # ------------------------------------------------------------------ #
    # Stato derivato
    # ------------------------------------------------------------------ #
    def _state(self, entity_id: str | None) -> str | None:
        if not entity_id:
            return None
        st = self.hass.states.get(entity_id)
        return st.state if st else None

    def _current_postal_day(self, now: datetime | None = None) -> str:
        """Giorno 'postale': dopo l'orario di reset conta già per il giorno dopo."""
        now = now or dt_util.now()
        day: date = now.date()
        if now.time() >= _parse_time(self.settings[KEY_RESET_TIME]):
            day += timedelta(days=1)
        return day.isoformat()

    @property
    def status(self) -> str:
        st = self._state(self.mailbox)
        if st == STATE_ON:
            return STATUS_OPEN
        if st == STATE_OFF:
            return STATUS_CLOSED
        return STATUS_UNAVAILABLE

    @property
    def in_window(self) -> bool:
        """Fascia oraria notifiche (gestisce anche fasce a cavallo di mezzanotte)."""
        start = _parse_time(self.settings[KEY_START])
        end = _parse_time(self.settings[KEY_END])
        now = dt_util.now().time()
        if start == end:
            return True
        if start < end:
            return start <= now < end
        return now >= start or now < end

    @property
    def alarm_disarmed(self) -> bool:
        """Nessun allarme configurato = condizione sempre vera."""
        return self.alarm is None or self._state(self.alarm) == "disarmed"

    @property
    def someone_home(self) -> bool:
        """Nessun sensore presenza configurato = condizione sempre vera."""
        if not self.presence:
            return True
        return any(self._state(e) == STATE_ON for e in self.presence)

    @property
    def voice_allowed(self) -> bool:
        """Come nel package: Alexa/Google solo in fascia, allarme disinserito e presenza."""
        return self.in_window and self.alarm_disarmed and self.someone_home

    def _build(self) -> dict[str, Any]:
        return {
            **self.settings,
            "status": self.status,
            "count": self.count,
            "total": self.total,
            "last_delivery": self.last_delivery,
            "in_window": self.in_window,
            "alarm_disarmed": self.alarm_disarmed,
            "someone_home": self.someone_home,
            "voice_allowed": self.voice_allowed,
        }

    @callback
    def _publish(self) -> None:
        self.async_set_updated_data(self._build())

    # ------------------------------------------------------------------ #
    # Eventi
    # ------------------------------------------------------------------ #
    @callback
    def _on_other(self, _event: Event) -> None:
        self._publish()

    @callback
    def _on_minute(self, now: datetime) -> None:
        """Reset giornaliero (ex trigger 23:50) e aggiornamento fascia oraria."""
        day = self._current_postal_day(now)
        if day != self.postal_day:
            self.postal_day = day
            if self.count:
                _LOGGER.debug("%s: reset giornaliero posta", self.box_name)
            self.count = 0
            self._save()
        self._publish()

    @callback
    def _on_mailbox(self, event: Event) -> None:
        """Apertura cassetta (off -> on) = posta consegnata."""
        old = event.data.get("old_state")
        new = event.data.get("new_state")
        if new is None or new.state != STATE_ON:
            self._publish()
            return
        if old is None or old.state != STATE_OFF:
            # da unavailable/unknown -> on non conta (come il from: 'Chiusa' del package)
            self._publish()
            return

        now = dt_util.now()
        debounce = int(self.settings[KEY_DEBOUNCE])
        if debounce and self.last_delivery:
            last = dt_util.parse_datetime(self.last_delivery)
            if last and (now - last).total_seconds() < debounce:
                _LOGGER.debug("%s: apertura ignorata (antirimbalzo)", self.box_name)
                self._publish()
                return

        self.count += 1
        self.total += 1
        self.last_delivery = now.isoformat()
        self.postal_day = self._current_postal_day(now)
        self._save()
        self._publish()
        self._fire_event(now)

    def _photo_url(self) -> str | None:
        if not self.camera:
            return None
        st = self.hass.states.get(self.camera)
        pic = st.attributes.get("entity_picture") if st else None
        if not pic:
            return None
        try:
            base = get_url(self.hass, allow_external=False, prefer_external=False)
        except NoURLAvailableError:
            return None
        return f"{base}{pic}"

    def _fire_event(self, now: datetime) -> None:
        device = next(
            (
                d
                for d in dr.async_entries_for_config_entry(
                    dr.async_get(self.hass), self.entry_id
                )
                if (DOMAIN, self.entry_id) in d.identifiers
            ),
            None,
        )
        s = self.settings
        self.hass.bus.async_fire(
            EVENT_NAME,
            {
                "entry_id": self.entry_id,
                "device_id": device.id if device else None,
                "cassetta": self.box_name,
                "conteggio": self.count,
                "totale": self.total,
                "ora": now.strftime("%H:%M"),
                "data_ora": now.strftime("%d/%m/%Y-%H:%M:%S"),
                "titolo": TITLE,
                "messaggio": MSG_PUSH,
                "messaggio_voce": MSG_VOICE,
                "messaggio_foto": MSG_PHOTO,
                "messaggio_consegna": f"Posta Consegnata - {now.strftime('%d/%m/%Y-%H:%M:%S')}",
                "camera": self.camera,
                "foto_url": self._photo_url(),
                "in_fascia": self.in_window,
                "allarme_disinserito": self.alarm_disarmed,
                "presenza": self.someone_home,
                "voce_consentita": self.voice_allowed,
                "notifica_push": bool(s[KEY_NOTIFY_PUSH]),
                "notifica_alexa": bool(s[KEY_NOTIFY_ALEXA]),
                "notifica_google": bool(s[KEY_NOTIFY_GOOGLE]),
                "foto": bool(s[KEY_SNAP]),
            },
        )

    # ------------------------------------------------------------------ #
    # Azioni / impostazioni (chiamate dalle entità)
    # ------------------------------------------------------------------ #
    async def async_reset(self) -> None:
        """Azzera la posta del giorno (ex script.reset_posta)."""
        self.count = 0
        self._save()
        self._publish()

    async def async_set_setting(self, key: str, value: Any) -> None:
        """Aggiorna un'impostazione, la salva e notifica le entità."""
        self.settings[key] = value
        if key == KEY_RESET_TIME:
            # cambiando l'orario di reset non deve azzerare la posta già ricevuta
            self.postal_day = self._current_postal_day()
        self._save()
        self._publish()

    # ------------------------------------------------------------------ #
    # Persistenza
    # ------------------------------------------------------------------ #
    def _data_to_save(self) -> dict[str, Any]:
        return {
            "settings": self.settings,
            "conteggio": self.count,
            "totale": self.total,
            "ultima_consegna": self.last_delivery,
            "giorno_postale": self.postal_day,
        }

    @callback
    def _save(self) -> None:
        self._store.async_delay_save(self._data_to_save, 1)
