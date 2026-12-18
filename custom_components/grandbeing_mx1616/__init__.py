"""Inicialización de la integración Grandbeing MX1616."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import GrandbeingConfigEntry, GrandbeingCoordinator

PLATFORMS: list[Platform] = [
    Platform.MEDIA_PLAYER,
    Platform.REMOTE,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.BUTTON,
]


async def async_setup_entry(hass: HomeAssistant, entry: GrandbeingConfigEntry) -> bool:
    """Configura Grandbeing MX1616 desde una entrada de configuración."""
    coordinator = GrandbeingCoordinator(hass, entry)
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GrandbeingConfigEntry) -> bool:
    """Descarga una entrada de configuración."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
