"""Entidades Select técnicas para automatizaciones y escenas de la matriz MX1616."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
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
    """Crea los selectores de puerto para cada salida de la matriz."""
    coordinator = entry.runtime_data
    async_add_entities(
        GrandbeingOutputSelect(coordinator, out_port, out_name)
        for out_port, out_name in OUTPUTS.items()
    )


class GrandbeingOutputSelect(
    CoordinatorEntity[GrandbeingCoordinator], SelectEntity, RestoreEntity
):
    """Selector técnico de entrada HDMI para una salida de la matriz."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(INPUTS.keys())
    _attr_icon = "mdi:video-switch"

    def __init__(
        self,
        coordinator: GrandbeingCoordinator,
        out_port: int,
        out_name: str,
    ) -> None:
        """Inicializa el selector de salida."""
        super().__init__(coordinator)
        self._out_port = out_port
        self._attr_name = f"Entrada {out_name}"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_sel_out_{out_port}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry.entry_id)},
            name="Grandbeing MX1616",
            manufacturer="Grandbeing",
            model="MX1616 16x16 HDMI Matrix",
            configuration_url=f"http://{coordinator.host}",
        )

    async def async_added_to_hass(self) -> None:
        """Restaura la última opción seleccionada tras reiniciar Home Assistant."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state in self._attr_options:
            self.coordinator.restore_port_state(self._out_port, last_state.state)

    @property
    def current_option(self) -> str | None:
        """Devuelve la entrada activa en este puerto."""
        return self.coordinator.data.get(self._out_port)

    async def async_select_option(self, option: str) -> None:
        """Envía el comando HTTP para rutear la entrada elegida."""
        await self.coordinator.async_send_route(self._out_port, option)
