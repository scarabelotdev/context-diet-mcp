<p align="right">
  <img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> <strong>EN</strong>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# context-diet-mcp

> **Compress raw desktop telemetry, browser history, system vitals, knowledge graphs, and 6-hour activity digests by 15x–1,500x before feeding them to LLM agents via MCP.**

![context-diet-mcp preview](assets/preview.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![MCP Compatible](https://img.shields.io/badge/MCP-Claude%20%7C%20Cursor%20%7C%20Antigravity-emerald.svg)](https://modelcontextprotocol.io/)

AI coding agents burn massive context windows when they read raw JSON telemetry logs, multi-megabyte browser SQLite databases, or full knowledge graphs directly. **`context-diet-mcp`** sits between your local desktop state and your LLM client, aggregating and trimming data into deterministic, token-minimal JSON payloads.

---

## Token Compression Impact

| Data Source | Raw On-Disk Read | `context-diet-mcp` Payload | Compression |
| :--- | :--- | :--- | :--- |
| Daily window + typing + clipboard logs | ~450 KB – 2.4 MB JSON | ~2.5 KB (`get_now_context`) | **~180x – 960x** |
| Chromium `History` SQLite database | 15 MB – 60 MB binary | ~3 KB (`get_recent_urls`) | **~1,500x+** |
| 6-hour multi-sensor work block | ~1.2 MB across 5 sources | ~6 KB (`build_6h_digest_bundle`) | **~200x** |
| Local `graph.json` knowledge graph | 1 MB – 28 MB JSON | ~1.5 KB (`brain_query` / `brain_path`) | **~600x+** |
| System RAM + top processes + crashes | Full WMI/Event dump | ~1.2 KB (`get_system_vitals`) | **~15x – 40x** |

---

## Architecture

```mermaid
flowchart LR
    A[win-sensory-daemons\nSeer · Typer · Clipper · Ears] --> M
    B[Chromium History\nAtomic Read-Only Copy] --> M
    C[Windows Kernel / EventLog\nRAM · Crashes · Downloads] --> M
    D[Local graph.json\nBFS & Shortest Path] --> M
    E[Everything CLI es.exe\n15ms NTFS Search] --> M
    M[context-diet-mcp\nModular Compression Server] -->|Compact JSON\n15x-1500x smaller| L[Claude / Cursor / Antigravity]
```

---

## Quickstart (1 Command)

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt
python server.py --modules all
```

### Add to Claude Desktop / Cursor / Antigravity MCP Config

```json
{
  "mcpServers": {
    "context-diet": {
      "command": "python",
      "args": ["C:/path/to/context-diet-mcp/server.py", "--modules", "all"],
      "env": {
        "CONTEXT_DIET_HOME": "C:/Users/you/.context-diet"
      }
    }
  }
}
```

### Selective Module Isolation (`--modules`)

Keep RAM minimal by enabling only the modules you need:

```powershell
python server.py --modules sensory,browser,pulse
```

Available modules: `sensory`, `browser`, `pulse`, `everything`, `brain`, `cortex`.

---

## Tools Reference

| Module | Tool | Description |
| :--- | :--- | :--- |
| `sensory` | `get_now_context` | Live compact snapshot of open/focused windows, typing cadence, clipboard, audio chunks & pending todos |
| `sensory` | `search_timeline` | Unified keyword search across Seer, Typer, and Clipper logs |
| `sensory` | `trigger_sensory_flush` | Signals running Win32 sensory daemons to flush in-memory buffers to disk |
| `sensory` | `manage_todo` | Local JSON task list CRUD (`list`, `add`, `done`, `reopen`) |
| `sensory` | `send_toast` | Native Windows 10/11 desktop toast notification |
| `browser` | `get_recent_urls` | Read-only recent URLs from Chrome, Edge, Brave & Thorium via atomic temp SQLite snapshot |
| `browser` | `search_browser_history` | Keyword search across Chromium browser history without locking the live DB |
| `pulse` | `get_system_vitals` | Physical RAM usage/alerts (8 GB RAM friendly), free disk space, and top memory processes |
| `pulse` | `check_recent_crashes` | Recent `CrashDumps`, daemon error logs, and Windows Application Event Log errors |
| `pulse` | `get_recent_downloads` | Files downloaded within the last N hours |
| `everything` | `pc_search_files` / `pc_recent_changes` | Optional ~15ms NTFS search bridge via Voidtools Everything `es.exe` |
| `brain` | `brain_query` / `brain_path` / `brain_summary` | Scoped subgraph queries and shortest semantic path over any local Graphify/NetworkX `graph.json` |
| `cortex` | `build_6h_digest_bundle` | Single consolidated 6-hour bundle merging all sensors, browser URLs, audio chunks & RAM state |

---

## Run Tests

```powershell
pytest -v
```

Pairs naturally with [`win-sensory-daemons`](https://github.com/scarabelotdev/win-sensory-daemons) and [`everything-mft-mcp`](https://github.com/scarabelotdev/everything-mft-mcp).

## License

MIT — see [LICENSE](LICENSE).
