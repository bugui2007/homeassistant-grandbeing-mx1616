"""Flujo de configuración por interfaz web para Grandbeing MX1616."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST

from .const import DEFAULT_HOST, DOMAIN


class GrandbeingMX1616ConfigFlow(ConfigFlow, domain=DOMAIN):
    """Maneja el flujo de configuración de Grandbeing MX1616."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Paso inicial al agregar la integración desde la UI."""
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            await self.async_set_unique_id(f"mx1616_{host}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=f"Grandbeing MX1616 ({host})",
                data={CONF_HOST: host},
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
                }
            ),
        )
