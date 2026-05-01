# Local WebSocket MCP Server

[![HACS Action](https://github.com/rudyll/ws_mcp_server_r/actions/workflows/hacs.yaml/badge.svg)](https://github.com/rudyll/ws_mcp_server_r/actions/workflows/hacs.yaml)
[![Validate with hassfest](https://github.com/rudyll/ws_mcp_server_r/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/rudyll/ws_mcp_server_r/actions/workflows/hassfest.yaml)
[![SafeSkill 50/100](https://img.shields.io/badge/SafeSkill-50%2F100_Use%20with%20Caution-orange)](https://safeskill.dev/scan/rudyll-ws-mcp-server-r)

Home Assistant custom integration that exposes a **WebSocket MCP (Model Context Protocol) server** at `/api/ws_mcp_server/ws`.

Any MCP client that speaks JSON-RPC 2.0 over WebSocket can connect and call Home Assistant tools — control lights, check sensors, run automations, etc.

> Based on [c1pher-cn/ha-mcp-for-xiaozhi](https://github.com/c1pher-cn/ha-mcp-for-xiaozhi). This fork removes the dependency on a specific cloud service and focuses on local-only WebSocket access for devices like [StackChan](https://github.com/stack-chan/stack-chan).

## How it works

```
MCP Client (device / proxy)
    │
    │  WebSocket + Bearer token
    ▼
Home Assistant (/api/ws_mcp_server/ws)
    │
    ├─ tools/list  → returns all exposed HA tools
    ├─ tools/call  → executes HA actions (turn on light, etc.)
    └─ prompts     → returns Assist API prompt
```

The integration uses Home Assistant's built-in **Assist API** (or any configured LLM API) to determine which tools are available. Tools correspond to entities you have exposed to the voice assistant.

## Installation (HACS)

1. Open HACS in Home Assistant
2. Click the three-dot menu (top right) → **Custom repositories**
3. Add `https://github.com/rudyll/ws_mcp_server_r` with category **Integration**
4. Search for "Local WebSocket MCP Server" and install
5. Restart Home Assistant

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **Local WebSocket MCP Server**
3. Select which tool set to expose (default: **Assist** — standard HA voice-assistant controls)
4. Done

## Connecting a client

The WebSocket endpoint requires authentication. Use a **Long-Lived Access Token** (create one in **Profile → Security → Long-Lived Access Tokens**).

```
ws://<ha-host>:8123/api/ws_mcp_server/ws
Authorization: Bearer <your-long-lived-token>
```

### MCP handshake

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"my-client","version":"1.0"}}}
```

### List tools

```json
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
```

### Call a tool

```json
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"HassTurnOn","arguments":{"name":"Living Room Light"}}}
```

## Exposed tools

The tools depend on which entities you have exposed to the Home Assistant voice assistant:

**Settings → Voice assistants → Expose**

Common tools include `HassTurnOn`, `HassTurnOff`, `HassGetState`, `HassSetPosition`, `HassLightSet`, etc.

## Requirements

- Home Assistant 2025.7.0 or later
- HACS installed

## License

MIT — see [LICENSE](LICENSE)

Based on [ha-mcp-for-xiaozhi](https://github.com/c1pher-cn/ha-mcp-for-xiaozhi) by [@c1pher-cn](https://github.com/c1pher-cn).
