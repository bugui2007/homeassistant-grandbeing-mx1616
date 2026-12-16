"""Coordinador central para la matriz Grandbeing MX1616 (sin polling periódico)."""

from __future__ import annotations

import asyncio
import logging
import re

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN, INPUT_BY_PORT, INPUTS, OUTPUTS

_LOGGER = logging.getLogger(__name__)

# Expresión regular exacta para la respuesta HTML: Output4->Input16
_OUTPUT_PATTERN = re.compile(r"Output(\d+)->Input(\d+)")

type GrandbeingConfigEntry = ConfigEntry[GrandbeingCoordinator]


class GrandbeingCoordinator(DataUpdateCoordinator[dict[int, str]]):
    """Gestiona el estado y los comandos HTTP de la matriz Grandbeing MX1616."""

    def __init__(self, hass: HomeAssistant, entry: GrandbeingConfigEntry) -> None:
        """Inicializa el coordinador sin intervalo de polling (update_interval=None)."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry.data[CONF_HOST]}",
            update_interval=None,
        )
        self.host: str = entry.data[CONF_HOST]
        self.entry = entry
        self._lock = asyncio.Lock()
        self.data: dict[int, str] = {}
        self.last_command: str = "Ninguno"
        self.connection_status: str = "En espera"

    def restore_port_state(self, out_port: int, source_name: str) -> None:
        """Restaura el estado de un puerto desde la base de datos al iniciar HA."""
        if out_port not in self.data and source_name in INPUTS:
            self.data[out_port] = source_name

    def _parse_matrix_html(self, html: str) -> dict[int, str]:
        """Extrae el mapeo real OutputX->InputY del HTML devuelto por la matriz."""
        parsed: dict[int, str] = dict(self.data)
        matches = _OUTPUT_PATTERN.findall(html)
        if not matches:
            return parsed

        for out_str, in_str in matches:
            out_port = int(out_str)
            in_port = int(in_str)
            if out_port in OUTPUTS and out_port != 0:
                if in_port in INPUT_BY_PORT:
                    parsed[out_port] = INPUT_BY_PORT[in_port]
                else:
                    parsed[out_port] = f"Entrada {in_port}"

        # Si las 16 salidas comparten la misma fuente, reflejarlo en 'Todos los TVs' (0)
        active_values = {
            parsed[p] for p in OUTPUTS if p != 0 and p in parsed
        }
        if len(active_values) == 1 and len([p for p in OUTPUTS if p != 0 and p in parsed]) == 16:
            parsed[0] = next(iter(active_values))
        elif 0 in parsed:
            parsed.pop(0)

        return parsed

    async def async_send_route(self, out_port: int, source_name: str) -> None:
        """Envía comando o<OUT>:<IN> y actualiza todas las salidas con la respuesta."""
        in_port = INPUTS.get(source_name)
        if in_port is None:
            raise HomeAssistantError(f"Entrada no válida: {source_name}")

        cmd = f"o{out_port}:{in_port}"
        url = f"http://{self.host}/get_data?type=port&cmd={cmd}"
        await self._execute_http(url, cmd, fallback_out=out_port, fallback_source=source_name)

    async def async_manual_sync(self) -> None:
        """Consulta el estado actual de la matriz sin modificar ningún ruteo."""
        url = f"http://{self.host}/get_data?type=port"
        await self._execute_http(url, "sync")

    async def _execute_http(
        self,
        url: str,
        cmd_label: str,
        fallback_out: int | None = None,
        fallback_source: str | None = None,
    ) -> None:
        """Ejecuta la petición HTTP protegida por Lock y actualiza los listeners."""
        session = async_get_clientsession(self.hass)
        async with self._lock:
            try:
                async with asyncio.timeout(5):
                    async with session.get(url) as response:
                        response.raise_for_status()
                        html = await response.text()
            except (aiohttp.ClientError, TimeoutError) as err:
                self.connection_status = "Error de red"
                self.async_set_updated_data(self.data)
                raise HomeAssistantError(
                    f"No se pudo comunicar con Grandbeing MX1616 ({self.host}): {err}"
                ) from err

            new_data = self._parse_matrix_html(html)

            # Respaldo por si el HTML viniera vacío en algún firmware
            if fallback_out is not None and fallback_source is not None:
                if fallback_out == 0:
                    for port in OUTPUTS:
                        new_data[port] = fallback_source
                else:
                    new_data[fallback_out] = fallback_source

            self.last_command = cmd_label
            self.connection_status = "Conectado"
            self.async_set_updated_data(new_data)
