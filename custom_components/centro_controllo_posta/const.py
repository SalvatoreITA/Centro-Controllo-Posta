"""Costanti per l'integrazione Centro Controllo Posta (DomHouse.it)."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "centro_controllo_posta"
VERSION = "2.0.1"
MANUFACTURER = "DomHouse.it"
MODEL = "Centro Controllo Posta"

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TIME,
]

# Prefisso entity_id: es. sensor.posta_cassetta_posta_ricevuta
ENTITY_PREFIX = "posta"

# ---- Chiavi di configurazione (config entry data/options) ----
CONF_NAME = "nome"
CONF_MAILBOX = "sensore_cassetta"
CONF_CAMERA = "camera"
CONF_ALARM = "allarme"
CONF_PRESENCE = "sensori_presenza"

# ---- Storage ----
STORAGE_VERSION = 1

# ---- Impostazioni regolabili a runtime (persistenti) ----
KEY_NOTIFY_PUSH = "notifica_push"
KEY_NOTIFY_ALEXA = "notifica_alexa"
KEY_NOTIFY_GOOGLE = "notifica_google"
KEY_SNAP = "foto"
KEY_START = "orario_inizio_notifiche"
KEY_END = "orario_fine_notifiche"
KEY_RESET_TIME = "orario_reset"
KEY_DEBOUNCE = "antirimbalzo"

DEFAULT_SETTINGS: dict = {
    KEY_NOTIFY_PUSH: True,
    KEY_NOTIFY_ALEXA: False,
    KEY_NOTIFY_GOOGLE: False,
    KEY_SNAP: False,
    KEY_START: "07:00:00",
    KEY_END: "22:00:00",
    KEY_RESET_TIME: "23:50:00",
    KEY_DEBOUNCE: 60,
}

DEBOUNCE_MIN, DEBOUNCE_MAX = 0, 900

# ---- Entità di sola lettura ----
KEY_STATUS = "stato"
KEY_COUNT = "posta_ricevuta"
KEY_TOTAL = "posta_totale"
KEY_LAST = "ultima_consegna"
KEY_HAS_MAIL = "posta"
KEY_WINDOW = "fascia_attiva"

# ---- Pulsanti ----
KEY_BTN_RESET = "azzera"

# ---- Stati del sensore "Stato" (ex sensor.sensore_posta) ----
STATUS_OPEN = "aperta"
STATUS_CLOSED = "chiusa"
STATUS_UNAVAILABLE = "non_disponibile"
STATUS_OPTIONS = [STATUS_OPEN, STATUS_CLOSED, STATUS_UNAVAILABLE]

# ---- Messaggi (identici al package) ----
TITLE = "🏡  Casa"
MSG_PUSH = "📭 C'è Posta per Te! 📭"
MSG_VOICE = "C'è Posta per Te!"
MSG_PHOTO = "Foto Cancello"

# ---- Evento per blueprint / automazioni ----
EVENT_NAME = f"{DOMAIN}_evento"
