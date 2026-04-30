import logging
import anyio
import aiohttp
import aiohttp.web
from mcp import types
from mcp.shared.message import SessionMessage

from homeassistant.components import conversation
from homeassistant.components.http import HomeAssistantView
from homeassistant.const import CONF_LLM_HASS_API
from homeassistant.core import HomeAssistant
from homeassistant.helpers import llm

from .const import DOMAIN
from .server import create_server
from .types import WsMCPServerConfigEntry

_LOGGER = logging.getLogger(__name__)

WS_PATH = "/api/ws_mcp_server/ws"


async def async_setup_entry(hass: HomeAssistant, entry: WsMCPServerConfigEntry) -> bool:
    """Set up MCP Server from a config entry."""
    hass.http.register_view(WsMCPServerView(hass, entry))
    return True


class WsMCPServerView(HomeAssistantView):
    """WebSocket endpoint that speaks MCP to connected clients."""

    url = WS_PATH
    name = "api:ws_mcp_server:ws"
    requires_auth = True

    def __init__(self, hass: HomeAssistant, entry: WsMCPServerConfigEntry) -> None:
        self.hass = hass
        self.entry = entry

    async def get(self, request: aiohttp.web.Request) -> aiohttp.web.WebSocketResponse:
        """Accept a WebSocket connection and serve MCP."""
        ws = aiohttp.web.WebSocketResponse()
        await ws.prepare(request)
        _LOGGER.info("MCP client connected from %s", request.remote)

        llm_api_id = self.entry.data.get(CONF_LLM_HASS_API, llm.LLM_API_ASSIST)
        context = llm.LLMContext(
            platform=DOMAIN,
            context={},
            language="*",
            assistant=conversation.DOMAIN,
            device_id=None,
        )

        server = await create_server(self.hass, llm_api_id, context)
        options = await self.hass.async_add_executor_job(server.create_initialization_options)

        read_stream_writer, read_stream = anyio.create_memory_object_stream(0)
        write_stream, write_stream_reader = anyio.create_memory_object_stream(0)

        async def ws_reader():
            async for msg in ws:
                if msg.type == aiohttp.WSMsgType.TEXT:
                    try:
                        json_data = msg.json()
                        message = types.JSONRPCMessage.model_validate(json_data)
                        session_message = SessionMessage(message)
                        _LOGGER.debug("mcp reader: %s", session_message)
                        await read_stream_writer.send(session_message)
                    except Exception as err:
                        _LOGGER.error("Invalid MCP message: %s", err)
                elif msg.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.ERROR):
                    _LOGGER.info("WebSocket closed/error: %s", msg)
            await read_stream_writer.aclose()

        async def ws_writer():
            async for session_message in write_stream_reader:
                _LOGGER.debug("mcp writer: %s", session_message)
                actual_message = session_message.message
                await ws.send_str(actual_message.model_dump_json(by_alias=True, exclude_none=True))

        try:
            async with anyio.create_task_group() as tg:
                tg.start_soon(ws_reader)
                tg.start_soon(ws_writer)
                await server.run(read_stream, write_stream, options)
        except Exception as e:
            _LOGGER.warning("MCP session ended: %s", e)
        finally:
            if not ws.closed:
                await ws.close()
            _LOGGER.info("MCP client disconnected from %s", request.remote)

        return ws
