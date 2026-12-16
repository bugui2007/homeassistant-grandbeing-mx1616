"""Entidades Select para las 16 entradas independientes de la matriz MX1616."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import INPUTS, OUTPUTS, get_input_device_info
from .coordinator import GrandbeingConfigEntry, GrandbeingCoordinator

# Opciones de destino: salida global (0) + las 16 salidas individuales
_OUTPUT_BY_NAME: dict[str, int] = {name: port for port, name in OUTPUTS.items()}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrandbeingConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Crea un sub-dispositivo independiente por cada una de las 16 entradas."""
    coordinator = entry.runtime_data
    async_add_entities(
        GrandbeingInputSelect(coordinator, in_port, in_name)
        for in_name, in_port in INPUTS.items()
    )


class GrandbeingInputSelect(CoordinatorEntity[GrandbeingCoordinator], SelectEntity):
    """Selector de destino para una entrada HDMI independiente (IN 1-16)."""

    _attr_has_entity_name = True
    _attr_name = "Enviar a"
    _attr_options = list(_OUTPUT_BY_NAME.keys())
    _attr_icon = "mdi:import"

    def __init__(
        self,
        coordinator: GrandbeingCoordinator,
        in_port: int,
        in_name: str,
    ) -> None:
        """Inicializa la entrada en su propio sub-dispositivo independiente."""
        super().__init__(coordinator)
        self._in_port = in_port
        self._in_name = in_name
        self._attr_unique_id = f"{coordinator.entry.entry_id}_sel_in_{in_port}"
        self._attr_device_info = get_input_device_info(
            coordinator.entry.entry_id, in_port, in_name
        )

    @property
    def current_option(self) -> str | None:
        """Indica a qué salida está ruteada esta entrada (o 'Todos los TVs')."""
        active_outputs = [
            OUTPUTS[out_port]
            for out_port, src_name in self.coordinator.data.items()
            if out_port != 0 and src_name == self._in_name and out_port in OUTPUTS
        ]
        if len(active_outputs) == 16:
            return OUTPUTS[0]
        if len(active_outputs) >= 1:
            return active_outputs[-1]
        return None

    @property
    def extra_state_attributes(self) -> dict[str, int | list[str]]:
        """Lista todas las salidas que actualmente reciben esta entrada."""
        active_outputs = [
            OUTPUTS[out_port]
            for out_port, src_name in self.coordinator.data.items()
            if out_port != 0 and src_name == self._in_name and out_port in OUTPUTS
        ]
        return {
            "input_port": self._in_port,
            "active_outputs": active_outputs,
        }

    async def async_select_option(self, option: str) -> None:
        """Envía esta entrada hacia la salida elegida (o hacia Todos los TVs)."""
        out_port = _OUTPUT_BY_NAME.get(option)
        if out_port is not None:
            await self.coordinator.async_send_route(out_port, self._in_name)
