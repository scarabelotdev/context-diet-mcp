"""Cortex Digest Bridge — compiles a single ultra-compact 6-hour multi-source bundle for LLM agents."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from modules import (
    BLOCK_SLOTS,
    current_block_slot,
    fmt_dur,
    get_clipper_logs_dir,
    get_ears_rec_dir,
    get_seer_logs_dir,
    get_typer_logs_dir,
    load_json,
    resolve_date,
)
from modules.browser import _query_browser_db, get_browser_histories
from modules.pulse import _get_memory_stats


def _load_block(base_dir: Path, date_str: str, slot: str) -> Dict[str, Any] | None:
    p = base_dir / date_str / f"block_{slot}.json"
    if p.exists():
        return load_json(p)
    live = load_json(base_dir / date_str / "day_live.json")
    if live and live.get("BlockSlot") == slot:
        return live
    return None


def build_6h_digest_bundle_impl(date: str = "today", block: str = "current") -> Dict[str, Any]:
    target_date = resolve_date(date)
    slot = current_block_slot() if block == "current" else block
    if slot not in BLOCK_SLOTS:
        slot = current_block_slot()

    slot_idx = BLOCK_SLOTS.index(slot)
    seer_b = _load_block(get_seer_logs_dir(), target_date, slot) or {}
    typer_b = _load_block(get_typer_logs_dir(), target_date, slot) or {}
    clip_b = _load_block(get_clipper_logs_dir(), target_date, slot) or {}

    ears_chunks: List[Dict[str, Any]] = []
    rec_dir = get_ears_rec_dir() / target_date
    if rec_dir.exists():
        for f in sorted(rec_dir.glob("*.ogg")):
            try:
                hh = int(f.stem.split("-")[0])
                if hh // 6 == slot_idx:
                    kb = round(f.stat().st_size / 1024.0, 1)
                    if kb >= 3.0:
                        ears_chunks.append({"file": f.name, "path": str(f), "size_kb": kb})
            except Exception:
                continue
    ears_chunks.sort(key=lambda c: -c["size_kb"])

    urls: List[Dict[str, Any]] = []
    start_hh = slot_idx * 6
    end_hh = (slot_idx + 1) * 6
    for bname, bpath in get_browser_histories().items():
        for u in _query_browser_db(bname, bpath, since_hours=48, query=None, limit=40):
            ts = u.get("visited_at") or ""
            if ts.startswith(target_date):
                try:
                    hh = int(ts[11:13])
                    if start_hh <= hh < end_hh:
                        u.pop("_sort_ts", None)
                        urls.append(u)
                except Exception:
                    pass

    seer_wins = list((seer_b.get("Windows") or {}).values()) if "Windows" in seer_b else (seer_b.get("TopWindowsByFocus") or [])
    seer_top = sorted(seer_wins, key=lambda w: -int(w.get("FocusSeconds") or 0))[:10]

    return {
        "status": "success",
        "date": target_date,
        "block": slot,
        "system_memory": _get_memory_stats(),
        "seer": {
            "active_time": fmt_dur(seer_b.get("ActiveSeconds") or 0),
            "afk_time": fmt_dur(seer_b.get("AfkSeconds") or 0),
            "top_windows": [
                {
                    "process": w.get("ProcessName"),
                    "title": w.get("Title"),
                    "project": w.get("ProjectTag"),
                    "focus": fmt_dur(w.get("FocusSeconds") or 0),
                    "open": fmt_dur(w.get("OpenSeconds") or 0),
                }
                for w in seer_top
            ],
            "interruptions": (seer_b.get("Interruptions") or [])[:10],
        },
        "typer": {
            "words": typer_b.get("TotalWords", 0),
            "shortcuts": typer_b.get("TotalShortcuts", 0),
            "top_shortcuts": typer_b.get("TopShortcuts") or typer_b.get("ShortcutTotals") or {},
            "sessions": [
                {
                    "time": f"{str(s.get('Start',''))[11:16]}-{str(s.get('End',''))[11:16]}",
                    "process": s.get("ProcessName"),
                    "project": s.get("ProjectTag"),
                    "text": (s.get("Text") or "")[:300],
                }
                for s in (typer_b.get("Sessions") or [])[-12:]
            ],
        },
        "clipper": {
            "total_clips": clip_b.get("TotalClips", 0),
            "items": [
                {
                    "time": str(it.get("Timestamp", ""))[11:19],
                    "kind": it.get("Kind"),
                    "project": it.get("ProjectTag"),
                    "preview": it.get("Preview"),
                }
                for it in (clip_b.get("Items") or [])[-15:]
            ],
        },
        "browser_urls": urls[:20],
        "ears_audio_chunks": ears_chunks[:15],
    }


def register(mcp: Any) -> None:
    @mcp.tool()
    def build_6h_digest_bundle(date: str = "today", block: str = "current") -> Dict[str, Any]:
        """Consolidate Seer, Typer, Clipper, Browser, Ears, and RAM vitals for a 6-hour window into one compact payload."""
        return build_6h_digest_bundle_impl(date=date, block=block)
