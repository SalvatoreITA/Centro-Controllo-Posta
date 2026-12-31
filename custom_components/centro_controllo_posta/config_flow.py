"""Config flow: una voce per ogni cassetta della posta."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector
from homeassistant.util import slugify

from .const import CONF_ALARM, CONF_CAMERA, CONF_MAILBOX, CONF_NAME, CONF_PRESENCE, DOMAIN


def _opt(key: str, current: dict[str, Any]) -> vol.Optional:
    """Optional con suggested_value: si può svuotare dal form."""
    value = current.get(key)
    if value:
        return vol.Optional(key, description={"suggested_value": value})
    return vol.Optional(key)


def _schema(current: dict[str, Any], with_name: bool) -> vol.Schema:
    fields: dict = {}
    if with_name:
        fields[vol.Required(CONF_NAME, default=current.get(CONF_NAME, "Cassetta"))] = (
            selector.TextSelector()
        )
    fields[vol.Required(CONF_MAILBOX, default=current.get(CONF_MAILBOX, vol.UNDEFINED))] = (
        selector.EntitySelector(
            selector.EntitySelectorConfig(domain=["binary_sensor", "input_boolean"])
        )
    )
    fields[_opt(CONF_CAMERA, current)] = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="camera")
    )
    fields[_opt(CONF_ALARM, current)] = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="alarm_control_panel")
    )
    fields[_opt(CONF_PRESENCE, current)] = selector.EntitySelector(
        selector.EntitySelectorConfig(
            domain=["binary_sensor", "input_boolean"], multiple=True
        )
    )
    return vol.Schema(fields)


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    out = dict(user_input)
    for key in (CONF_CAMERA, CONF_ALARM):
        out[key] = out.get(key) or None
    out[CONF_PRESENCE] = list(out.get(CONF_PRESENCE) or [])
    return out


class PostaConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Aggiunge una cassetta della posta."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            if not name:
                errors[CONF_NAME] = "nome_vuoto"
            else:
                await self.async_set_unique_id(slugify(name))
                self._abort_if_unique_id_configured()
                user_input[CONF_NAME] = name
                return self.async_create_entry(title=name, data=_clean(user_input))

        return self.async_show_form(
            step_id="user",
            data_schema=_schema(user_input or {}, with_name=True),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> PostaOptionsFlow:
        return PostaOptionsFlow(config_entry)


class PostaOptionsFlow(config_entries.OptionsFlow):
    """Modifica sensori/camera/allarme/presenza di una cassetta esistente."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=_clean(user_input))

        current = {**self._entry.data, **self._entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=_schema(current, with_name=False),
        )
