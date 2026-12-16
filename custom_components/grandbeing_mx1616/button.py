"""Botón de sincronización manual para Grandbeing MX1616."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import GrandbeingConfigEntry, GrandbeingCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrandbeingConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Crea el botón de sincronización manual."""
    coordinator = entry.runtime_data
    async_add_entities([GrandbeingSyncButton(coordinator)])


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
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry.entry_id)},
            name="Grandbeing MX1616",
            manufacturer="Grandbeing",
            model="MX1616 16x16 HDMI Matrix",
            configuration_url=f"http://{coordinator.host}",
        )

    async def async_press(self) -> None:
        """Ejecuta una lectura única de estado en la matriz."""
        await self.coordinator.async_manual_sync()
