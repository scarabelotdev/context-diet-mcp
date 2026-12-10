# context-diet-mcp

Modular stdio MCP server that aggregates and trims local Windows telemetry, Chromium browser history, system memory/crash stats, Everything searches, and local knowledge graphs into small JSON payloads before returning them to an LLM client.

Pairs with [`win-sensory-daemons`](https://github.com/scarabelotdev/win-sensory-daemons).

## Modules (`--modules`)

Enable only what you need (`--modules all` or a comma-separated subset such as `--modules sensory,browser,pulse`):

| Module | Tools | Data source |
| :--- | :--- | :--- |
| `sensory` | `get_now_context`, `search_timeline`, `trigger_sensory_flush`, `manage_todo`, `send_toast` | 6h JSON/Markdown logs from `win-sensory-daemons` |
| `browser` | `get_recent_urls`, `search_browser_history` | Read-only temp copy of Chromium `History` SQLite (Chrome, Edge, Brave, Thorium) |
| `pulse` | `get_system_vitals`, `check_recent_crashes`, `get_recent_downloads` | Windows RAM/disk/processes, `CrashDumps`, Application Event Log |
| `everything` | `pc_search_files`, `pc_recent_changes` | Optional Voidtools Everything `es.exe` bridge |
| `brain` | `brain_query`, `brain_path`, `brain_summary` | BFS subgraph & shortest path over local NetworkX/Graphify `graph.json` |
| `cortex` | `build_6h_digest_bundle` | Single merged 6-hour snapshot across active modules |

## Setup & Tests

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt

pytest -v
python server.py --modules all
```

MCP client configuration example:

```json
{
  "mcpServers": {
    "context-diet": {
      "command": "python",
      "args": ["C:/path/to/context-diet-mcp/server.py", "--modules", "sensory,browser,pulse"],
      "env": {
        "CONTEXT_DIET_HOME": "C:/Users/you/.context-diet"
      }
    }
  }
}
```

## Caveats

- `browser` copies the Chromium `History` SQLite file to a temporary file before querying so it never locks a running browser profile.
- `sensory`, `pulse`, and `everything` target Windows.

## License

MIT — see [LICENSE](LICENSE).
