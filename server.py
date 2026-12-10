#!/usr/bin/env python3
"""
Context Diet MCP — High-Compression Desktop Telemetry & Context Server for LLM Agents.

Compresses raw desktop telemetry, browser history, system vitals, knowledge graphs,
and 6-hour activity digests by 15x-1500x before feeding them to AI coding agents via MCP.
Supports modular isolation via --modules or CONTEXT_DIET_MODULES.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

try:
    from mcp.server.fastmcp import FastMCP as MCPServer
except ImportError:
    from mcp.server.mcpserver import MCPServer

from modules import (
    brain_bridge,
    browser,
    cortex_bridge,
    everything_bridge,
    pulse,
    sensory,
)

AVAILABLE_MODULES = {
    "sensory": sensory,
    "browser": browser,
    "pulse": pulse,
    "everything": everything_bridge,
    "brain": brain_bridge,
    "cortex": cortex_bridge,
}


def create_server(module_spec: str = "all") -> MCPServer:
    mcp = MCPServer("context-diet")
    raw = (module_spec or "all").strip().lower()
    if raw == "all":
        selected = list(AVAILABLE_MODULES.keys())
    else:
        selected = [m.strip() for m in raw.split(",") if m.strip() in AVAILABLE_MODULES]
        if not selected:
            selected = list(AVAILABLE_MODULES.keys())

    for name in selected:
        AVAILABLE_MODULES[name].register(mcp)
    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Context Diet MCP — 15x-1500x context compression server for local LLM agents."
    )
    parser.add_argument(
        "--modules",
        default=os.environ.get("CONTEXT_DIET_MODULES", "all"),
        help="Comma-separated modules to enable (default: all). Options: " + ",".join(AVAILABLE_MODULES.keys()),
    )
    args, _ = parser.parse_known_args()
    srv = create_server(args.modules)
    srv.run()


if __name__ == "__main__":
    main()
