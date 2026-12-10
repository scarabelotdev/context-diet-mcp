"""Self-contained unit tests for Context Diet MCP (uses tmp_path fixtures, zero external dependencies)."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from modules import brain_bridge, browser, cortex_bridge, sensory


def test_sensory_now_context_and_search(tmp_path: Path, monkeypatch) -> None:
    today = datetime.now().strftime("%Y-%m-%d")
    seer_dir = tmp_path / "seer" / "logs" / today
    typer_dir = tmp_path / "typer" / "logs" / today
    clip_dir = tmp_path / "clipper" / "logs" / today
    ears_dir = tmp_path / "ears" / "recordings" / today
    todo_file = tmp_path / "todo" / "tasks.json"

    for d in (seer_dir, typer_dir, clip_dir, ears_dir, todo_file.parent):
        d.mkdir(parents=True, exist_ok=True)

    (seer_dir / "day_live.json").write_text(
        json.dumps({
            "BlockSlot": "12-18",
            "ActiveSeconds": 3600,
            "AfkSeconds": 300,
            "Windows": {
                "code": {
                    "ProcessName": "Code",
                    "Title": "server.py — context-diet-mcp",
                    "ProjectTag": "context-diet-mcp",
                    "FocusSeconds": 2400,
                    "OpenSeconds": 3600,
                    "IsStillOpen": True,
                }
            },
        }),
        encoding="utf-8",
    )
    (typer_dir / "day_live.json").write_text(
        json.dumps({
            "BlockSlot": "12-18",
            "TotalWords": 420,
            "TotalShortcuts": 19,
            "Sessions": [{"Start": f"{today}T14:00:00", "End": f"{today}T14:15:00", "ProcessName": "Code", "Title": "server.py", "Text": "pytest compression check"}],
        }),
        encoding="utf-8",
    )
    (clip_dir / "day_live.json").write_text(
        json.dumps({
            "BlockSlot": "12-18",
            "TotalClips": 2,
            "Items": [{"Timestamp": f"{today}T14:10:00", "Kind": "Text", "ProcessName": "Code", "WindowTitle": "server.py", "Preview": "MCPServer", "Content": "MCPServer compression"}],
        }),
        encoding="utf-8",
    )
    (ears_dir / "14-00-00.ogg").write_bytes(b"OggS" + b"\x00" * 4096)
    todo_file.write_text(json.dumps([{"id": 1, "title": "Ship release", "priority": "High", "done": False}]), encoding="utf-8")

    monkeypatch.setenv("SEER_LOGS_DIR", str(tmp_path / "seer" / "logs"))
    monkeypatch.setenv("TYPER_LOGS_DIR", str(tmp_path / "typer" / "logs"))
    monkeypatch.setenv("CLIPPER_LOGS_DIR", str(tmp_path / "clipper" / "logs"))
    monkeypatch.setenv("EARS_REC_DIR", str(tmp_path / "ears" / "recordings"))
    monkeypatch.setenv("TODO_FILE", str(todo_file))

    snap = sensory.get_now_context_impl()
    assert snap["status"] == "success"
    assert snap["seer"]["active_time"] == "1h"
    assert snap["typer"]["words"] == 420
    assert snap["clipper"]["total_clips"] == 2
    assert len(snap["ears"]["recent_chunks"]) == 1
    assert snap["todo_pending"][0]["title"] == "Ship release"

    found = sensory.search_timeline_impl("compression", date="today")
    assert found["status"] == "success"
    assert found["count"] >= 2

    bundle = cortex_bridge.build_6h_digest_bundle_impl(date="today", block="12-18")
    assert bundle["status"] == "success"
    assert bundle["seer"]["top_windows"][0]["process"] == "Code"
    assert len(bundle["ears_audio_chunks"]) == 1


def test_todo_crud(tmp_path: Path, monkeypatch) -> None:
    todo_file = tmp_path / "tasks.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))

    added = sensory.manage_todo_impl(action="add", title="Write benchmarks", priority="High")
    assert added["status"] == "success"
    tid = added["added"]["id"]

    listed = sensory.manage_todo_impl(action="list")
    assert listed["pending_count"] == 1

    done = sensory.manage_todo_impl(action="done", task_id=tid)
    assert done["updated"]["done"] is True


def test_brain_graph_query_and_path(tmp_path: Path) -> None:
    graph = {
        "nodes": [
            {"id": "n1", "label": "MCP Server", "source_file": "server.py"},
            {"id": "n2", "label": "Sensory Reader", "source_file": "modules/sensory.py"},
            {"id": "n3", "label": "Digest Bundle", "source_file": "modules/cortex_bridge.py"},
        ],
        "links": [
            {"source": "n1", "target": "n2", "relation": "registers"},
            {"source": "n2", "target": "n3", "relation": "feeds"},
        ],
    }
    (tmp_path / "graph.json").write_text(json.dumps(graph), encoding="utf-8")

    q = brain_bridge.brain_query_impl("Sensory", graph_dir=tmp_path)
    assert q["status"] == "success"
    assert q["matched_nodes"][0]["id"] == "n2"

    p = brain_bridge.brain_path_impl("MCP Server", "Digest Bundle", graph_dir=tmp_path)
    assert p["status"] == "success"
    assert p["path"] == ["n1", "n2", "n3"]

    s = brain_bridge.brain_summary_impl(graph_dir=tmp_path)
    assert s["node_count"] == 3
    assert s["edge_count"] == 2


def test_browser_sqlite_snapshot(tmp_path: Path) -> None:
    db_path = tmp_path / "History"
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE urls (url TEXT, title TEXT, visit_count INTEGER, last_visit_time INTEGER)")
    now_us = int((datetime.now(timezone.utc).replace(tzinfo=None) - browser.WEBKIT_EPOCH).total_seconds() * 1_000_000)
    conn.execute("INSERT INTO urls VALUES (?, ?, ?, ?)", ("https://modelcontextprotocol.io", "Model Context Protocol", 5, now_us))
    conn.commit()
    conn.close()

    rows = browser._query_browser_db("chrome", db_path, since_hours=6, query="protocol", limit=10)
    assert len(rows) == 1
    assert rows[0]["title"] == "Model Context Protocol"
