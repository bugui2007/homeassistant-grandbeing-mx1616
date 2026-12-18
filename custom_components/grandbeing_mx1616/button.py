"""Botones de sincronización y control remoto para Grandbeing MX1616."""

from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import OUTPUTS, get_hub_device_info, get_output_device_info
from .coordinator import GrandbeingConfigEntry, GrandbeingCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrandbeingConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Crea el botón de sincronización y los botones de remoto por salida."""
    coordinator = entry.runtime_data
    entities: list[ButtonEntity] = [GrandbeingSyncButton(coordinator)]

    for out_port, out_name in OUTPUTS.items():
        if out_port != 0 and not out_name.startswith("Salida "):
            entities.append(
                GrandbeingOutputRemoteButton(coordinator, out_port, out_name)
            )

    async_add_entities(entities)


class GrandbeingSyncButton(CoordinatorEntity[GrandbeingCoordinator], ButtonEntity):
    """Botón para consultar el estado actual de la matriz bajo demanda."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_name = "Sincronizar estado"
    _attr_icon = "mdi:sync"

    def __init__(self, coordinator: GrandbeingCoordinator) -> None:
        """Inicializa el botón."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_sync_button"
        self._attr_device_info = get_hub_device_info(
            coordinator.entry.entry_id, coordinator.host
        )

    async def async_press(self) -> None:
        """Ejecuta una lectura única de estado en la matriz."""
        await self.coordinator.async_manual_sync()


class GrandbeingOutputRemoteButton(
    CoordinatorEntity[GrandbeingCoordinator], ButtonEntity
):
    """Botón en cada salida para abrir el control remoto universal de su área."""

    _attr_has_entity_name = True
    _attr_name = "Control Remoto"
    _attr_icon = "mdi:remote-tv"

    def __init__(
        self,
        coordinator: GrandbeingCoordinator,
        out_port: int,
        out_name: str,
    ) -> None:
        """Inicializa el botón dentro del sub-dispositivo de la salida."""
        super().__init__(coordinator)
        self._out_port = out_port
        self._out_name = out_name
        self._attr_unique_id = f"{coordinator.entry.entry_id}_remote_btn_out_{out_port}"
        self._attr_device_info = get_output_device_info(
            coordinator.entry.entry_id, coordinator.host, out_port, out_name
        )

    async def async_press(self) -> None:
        """Detecta el área de la salida y abre el popup del control remoto."""
        area_id: str | None = None

        ent_reg = er.async_get(self.hass)
        if self.entity_id and (ent_entry := ent_reg.async_get(self.entity_id)):
            area_id = ent_entry.area_id
            if not area_id and ent_entry.device_id:
                dev_reg = dr.async_get(self.hass)
                if dev_entry := dev_reg.async_get(ent_entry.device_id):
                    area_id = dev_entry.area_id

        if not area_id:
            _LOGGER.warning(
                "La salida %s (%s) no tiene un área asignada para abrir el control remoto",
                self._out_name,
                self.entity_id,
            )
            return

        await self.hass.services.async_call(
            "script",
            "remoto_universal_por_area_popup",
            {"area": area_id},
            blocking=False,
        )
