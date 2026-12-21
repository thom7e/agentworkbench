# MCP server for AgentWorkbench

An optional server that exposes the HTTP API as [MCP](https://modelcontextprotocol.io) tools, so MCP clients (Claude Code, Claude Desktop and others) can use the workbench without `curl`. The main app does not depend on it.

Tools: `overview`, `briefing`, `open_tasks`, `add_task`, `complete_task`, `add_note`, `add_log`, `search`.

## Install

```bash
pip install -r examples/mcp-server/requirements.txt
```

Create a token under **Admin → API access**.

## Claude Code

```bash
claude mcp add agentworkbench \
  -e AWB_URL=https://workbench.example.com -e AWB_TOKEN=wb_... \
  -- python /path/to/agentworkbench/examples/mcp-server/server.py
```

## Other clients (JSON)

```json
{
  "mcpServers": {
    "agentworkbench": {
      "command": "python",
      "args": ["/path/to/agentworkbench/examples/mcp-server/server.py"],
      "env": {"AWB_URL": "https://workbench.example.com", "AWB_TOKEN": "wb_..."}
    }
  }
}
```

The server talks to your instance over the same token-protected API; revoke the token to cut it off.
