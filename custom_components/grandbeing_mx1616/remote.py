"""Entidades Remote para las salidas con TV de la matriz Grandbeing MX1616."""

from __future__ import annotations

from collections.abc import Iterable
import logging
from typing import Any

from homeassistant.components.remote import RemoteEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import OUTPUTS, get_output_device_info
from .coordinator import GrandbeingConfigEntry, GrandbeingCoordinator

_LOGGER = logging.getLogger(__name__)

# Traducción de comandos estándar de HausPanel/Android TV hacia DirecTV
_DIRECTV_KEYMAP: dict[str, str] = {
    "dpad_up": "up",
    "up": "up",
    "dpad_down": "down",
    "down": "down",
    "dpad_left": "left",
    "left": "left",
    "dpad_right": "right",
    "right": "right",
    "dpad_center": "select",
    "center": "select",
    "select": "select",
    "ok": "select",
    "back": "back",
    "return": "back",
    "home": "guide",
    "guide": "guide",
    "menu": "menu",
    "info": "info",
    "exit": "exit",
    "channel_up": "chanup",
    "chanup": "chanup",
    "channel_down": "chandown",
    "chandown": "chandown",
    "play": "play",
    "pause": "pause",
    "media_play_pause": "pause",
    "stop": "stop",
    "rewind": "rew",
    "fast_forward": "ffwd",
}


def _normalize(text: str) -> str:
    """Normaliza nombres quitando espacios y pasando a minúsculas."""
    return text.lower().replace(" ", "").replace("_", "").replace("-", "")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrandbeingConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Crea una entidad remote por cada salida nombrada de la matriz."""
    coordinator = entry.runtime_data
    async_add_entities(
        GrandbeingOutputRemote(coordinator, out_port, out_name)
        for out_port, out_name in OUTPUTS.items()
        if out_port != 0 and not out_name.startswith("Salida ")
    )


class GrandbeingOutputRemote(
    CoordinatorEntity[GrandbeingCoordinator], RemoteEntity
):
    """Control remoto dinámico vinculado a la fuente activa de cada salida."""

    _attr_has_entity_name = True
    _attr_name = "Mando"
    _attr_icon = "mdi:remote"

    def __init__(
        self,
        coordinator: GrandbeingCoordinator,
        out_port: int,
        out_name: str,
    ) -> None:
        """Inicializa el remote dentro del mismo sub-dispositivo de la salida."""
        super().__init__(coordinator)
        self._out_port = out_port
        self._out_name = out_name
        self._attr_unique_id = f"{coordinator.entry.entry_id}_remote_out_{out_port}"
        self._attr_device_info = get_output_device_info(
            coordinator.entry.entry_id, coordinator.host, out_port, out_name
        )

    @property
    def is_on(self) -> bool:
        """El control remoto está activo cuando hay una fuente ruteada."""
        return bool(self.coordinator.data.get(self._out_port))

    @property
    def current_activity(self) -> str | None:
        """Muestra el nombre de la fuente activa (ej. DTVLiving, Apple TV)."""
        return self.coordinator.data.get(self._out_port)

    def _find_target_remote(self, source_name: str) -> str | None:
        """Busca la entidad remote.* que coincide con la fuente ruteada actualmente."""
        target_norm = _normalize(source_name)
        if not target_norm:
            return None

        for state in self.hass.states.async_all("remote"):
            if state.entity_id == self.entity_id:
                continue
            ent_norm = _normalize(state.entity_id.removeprefix("remote."))
            fn_norm = _normalize(state.attributes.get("friendly_name", ""))
            if (
                target_norm in ent_norm
                or ent_norm in target_norm
                or (fn_norm and (target_norm in fn_norm or fn_norm in target_norm))
            ):
                return state.entity_id

        return None

    async def async_send_command(self, command: Iterable[str], **kwargs: Any) -> None:
        """Reenvía los comandos del mando al dispositivo fuente activo en esta salida."""
        source_name = self.coordinator.data.get(self._out_port)
        if not source_name:
            _LOGGER.debug(
                "No hay fuente activa en %s para enviar comando %s",
                self._out_name,
                list(command),
            )
            return

        target_remote = self._find_target_remote(source_name)
        if not target_remote:
            _LOGGER.warning(
                "No se encontró ninguna entidad remote.* compatible con la fuente '%s' en %s",
                source_name,
                self._out_name,
            )
            return

        is_directv = "dtv" in _normalize(source_name) or "directv" in _normalize(
            target_remote
        )

        mapped_commands: list[str] = []
        for cmd in command:
            if is_directv:
                mapped_commands.append(_DIRECTV_KEYMAP.get(cmd.lower(), cmd))
            else:
                mapped_commands.append(cmd)

        await self.hass.services.async_call(
            "remote",
            "send_command",
            {"entity_id": target_remote, "command": mapped_commands},
            blocking=False,
        )
