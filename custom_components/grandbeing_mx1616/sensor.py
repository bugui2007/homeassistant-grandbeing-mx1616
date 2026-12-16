"""Sensores de diagnóstico y estado general para Grandbeing MX1616."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, OUTPUTS
from .coordinator import GrandbeingConfigEntry, GrandbeingCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrandbeingConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Crea los sensores de diagnóstico y resumen de la matriz."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            GrandbeingConnectionSensor(coordinator),
            GrandbeingLastCommandSensor(coordinator),
            GrandbeingActiveSummarySensor(coordinator),
        ]
    )


class _GrandbeingBaseSensor(CoordinatorEntity[GrandbeingCoordinator], SensorEntity):
    """Clase base para sensores de la matriz."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: GrandbeingCoordinator) -> None:
        """Inicializa información común del dispositivo."""
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry.entry_id)},
            name="Grandbeing MX1616",
            manufacturer="Grandbeing",
            model="MX1616 16x16 HDMI Matrix",
            configuration_url=f"http://{coordinator.host}",
        )


class GrandbeingConnectionSensor(_GrandbeingBaseSensor):
    """Indica el estado de la última comunicación con la matriz."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_name = "Estado de conexión"
    _attr_icon = "mdi:lan-connect"

    def __init__(self, coordinator: GrandbeingCoordinator) -> None:
        """Inicializa el sensor de conexión."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_connection_status"

    @property
    def native_value(self) -> str:
        """Devuelve el estado de red."""
        return self.coordinator.connection_status


class GrandbeingLastCommandSensor(_GrandbeingBaseSensor):
    """Registra el último comando HTTP enviado a la matriz."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_name = "Último comando"
    _attr_icon = "mdi:console-line"

    def __init__(self, coordinator: GrandbeingCoordinator) -> None:
        """Inicializa el sensor de último comando."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_last_command"

    @property
    def native_value(self) -> str:
        """Devuelve el último comando ejecutado."""
        return self.coordinator.last_command


class GrandbeingActiveSummarySensor(_GrandbeingBaseSensor):
    """Muestra cuántas salidas activas tienen señal y el mapa completo en atributos."""

    _attr_name = "Salidas mapeadas"
    _attr_icon = "mdi:television-guide"

    def __init__(self, coordinator: GrandbeingCoordinator) -> None:
        """Inicializa el sensor resumen."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_active_summary"

    @property
    def native_value(self) -> int:
        """Cantidad de salidas individuales con estado conocido."""
        return sum(
            1 for port in OUTPUTS if port != 0 and port in self.coordinator.data
        )

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Devuelve el mapa completo Salida -> Entrada para consultas o templates."""
        return {
            name: self.coordinator.data.get(port, "Desconocido")
            for port, name in OUTPUTS.items()
            if port != 0
        }
