"""Shared configuration and helpers for Context Diet MCP modules."""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any


def _env_path(key: str, default: Path) -> Path:
    val = os.environ.get(key, "").strip()
    return Path(val).expanduser() if val else default


def get_base_home() -> Path:
    return _env_path("CONTEXT_DIET_HOME", Path.home() / ".context-diet")


def get_seer_logs_dir() -> Path:
    return _env_path("SEER_LOGS_DIR", get_base_home() / "seer" / "logs")


def get_typer_logs_dir() -> Path:
    return _env_path("TYPER_LOGS_DIR", get_base_home() / "typer" / "logs")


def get_clipper_logs_dir() -> Path:
    return _env_path("CLIPPER_LOGS_DIR", get_base_home() / "clipper" / "logs")


def get_ears_rec_dir() -> Path:
    return _env_path("EARS_REC_DIR", get_base_home() / "ears" / "recordings")


def get_todo_file() -> Path:
    return _env_path("TODO_FILE", get_base_home() / "todo" / "tasks.json")


def get_brain_graph_dir() -> Path:
    return _env_path("BRAIN_GRAPH_DIR", get_base_home() / "graphify-out")


def get_downloads_dir() -> Path:
    return _env_path("CONTEXT_DIET_DOWNLOADS_DIR", Path.home() / "Downloads")


BLOCK_SLOTS = ("00-06", "06-12", "12-18", "18-24")


def resolve_date(raw: str = "today") -> str:
    low = (raw or "today").strip().lower()
    now = datetime.now()
    if low in ("today", ""):
        return now.strftime("%Y-%m-%d")
    if low == "yesterday":
        return (now - timedelta(days=1)).strftime("%Y-%m-%d")
    return raw.strip()


def current_block_slot(dt: datetime | None = None) -> str:
    now = dt or datetime.now()
    return BLOCK_SLOTS[min(3, max(0, now.hour // 6))]


def load_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return None


def fmt_dur(seconds: int | float) -> str:
    sec = max(0, int(round(seconds)))
    if sec < 60:
        return f"{sec}s"
    mins, s = divmod(sec, 60)
    if mins < 60:
        return f"{mins}m {s:02d}s" if s else f"{mins}m"
    hrs, m = divmod(mins, 60)
    return f"{hrs}h {m:02d}m" if m else f"{hrs}h"
