"""Entidades Media Player para control estándar y por voz de la matriz MX1616."""

from __future__ import annotations

from homeassistant.components.media_player import (
    MediaPlayerDeviceClass,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, INPUTS, OUTPUTS
from .coordinator import GrandbeingConfigEntry, GrandbeingCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrandbeingConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Crea las entidades media_player para cada salida de la matriz."""
    coordinator = entry.runtime_data
    async_add_entities(
        GrandbeingOutputMediaPlayer(coordinator, out_port, out_name)
        for out_port, out_name in OUTPUTS.items()
    )


class GrandbeingOutputMediaPlayer(
    CoordinatorEntity[GrandbeingCoordinator], MediaPlayerEntity, RestoreEntity
):
    """Representa una salida de video de la matriz como un televisor estándar."""

    _attr_has_entity_name = True
    _attr_device_class = MediaPlayerDeviceClass.TV
    _attr_supported_features = MediaPlayerEntityFeature.SELECT_SOURCE
    _attr_source_list = list(INPUTS.keys())
    _attr_icon = "mdi:television-box"

    def __init__(
        self,
        coordinator: GrandbeingCoordinator,
        out_port: int,
        out_name: str,
    ) -> None:
        """Inicializa el media_player de salida."""
        super().__init__(coordinator)
        self._out_port = out_port
        self._attr_name = f"Matriz {out_name}"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_mp_out_{out_port}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry.entry_id)},
            name="Grandbeing MX1616",
            manufacturer="Grandbeing",
            model="MX1616 16x16 HDMI Matrix",
            configuration_url=f"http://{coordinator.host}",
        )

    async def async_added_to_hass(self) -> None:
        """Restaura la última fuente activa tras reiniciar Home Assistant."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and (src := last_state.attributes.get("source")):
            self.coordinator.restore_port_state(self._out_port, src)

    @property
    def state(self) -> MediaPlayerState:
        """Devuelve ON si tiene una fuente ruteada."""
        if self.source:
            return MediaPlayerState.ON
        return MediaPlayerState.IDLE

    @property
    def source(self) -> str | None:
        """Devuelve la entrada actualmente ruteada a este puerto."""
        return self.coordinator.data.get(self._out_port)

    @property
    def extra_state_attributes(self) -> dict[str, int | str | None]:
        """Expone el puerto físico de salida y entrada para templates."""
        src = self.source
        return {
            "output_port": self._out_port,
            "input_port": INPUTS.get(src) if src else None,
        }

    async def async_select_source(self, source: str) -> None:
        """Cambia la entrada de esta salida desde voz o interfaz."""
        await self.coordinator.async_send_route(self._out_port, source)
