"""The Model Context Protocol Server integration."""

from __future__ import annotations
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
import logging
from . import websocket_transport
from .const import DOMAIN
from .types import WsMCPServerConfigEntry

_LOGGER = logging.getLogger(__name__)

__all__ = [
    "CONFIG_SCHEMA",
    "DOMAIN",
    "async_setup",
    "async_setup_entry",
    "async_unload_entry",
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Model Context Protocol component."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: WsMCPServerConfigEntry) -> bool:
    """Set up Model Context Protocol Server from a config entry."""
    async def _system_started(event):
        try:
            await websocket_transport.async_setup_entry(hass, entry)
        except Exception as ex:
            _LOGGER.error("MCP server setup failed: %s", ex)

    if hass.is_running:
        await _system_started(None)
    else:
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _system_started)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: WsMCPServerConfigEntry) -> bool:
    """Unload a config entry."""
    return True
