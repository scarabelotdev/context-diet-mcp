"""Unified Live Sensory Reader & Safe Local Actions (Seer, Typer, Clipper, Ears, Todo, Flush, Toast)."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime
from typing import Any, Dict, List

from modules import (
    fmt_dur,
    get_clipper_logs_dir,
    get_ears_rec_dir,
    get_seer_logs_dir,
    get_todo_file,
    get_typer_logs_dir,
    load_json,
    resolve_date,
)


def _signal_event(name: str) -> bool:
    try:
        import win32event  # type: ignore

        h = win32event.OpenEvent(win32event.EVENT_MODIFY_STATE, False, name)
        win32event.SetEvent(h)
        h.Close()
        return True
    except Exception:
        return False


def get_now_context_impl() -> Dict[str, Any]:
    """Return a compact live snapshot of windows, typing cadence, clipboard, audio chunks, and pending todos."""
    today = resolve_date("today")

    seer_live = load_json(get_seer_logs_dir() / today / "day_live.json") or {}
    seer_wins = list((seer_live.get("Windows") or {}).values())
    open_now = sorted(
        [w for w in seer_wins if w.get("IsStillOpen")],
        key=lambda w: (-int(w.get("FocusSeconds") or 0), -int(w.get("OpenSeconds") or 0)),
    )[:10]
    top_focus = sorted(seer_wins, key=lambda w: -int(w.get("FocusSeconds") or 0))[:6]

    typer_live = load_json(get_typer_logs_dir() / today / "day_live.json") or {}
    typer_sessions = (typer_live.get("Sessions") or [])[-4:]

    clip_live = load_json(get_clipper_logs_dir() / today / "day_live.json") or {}
    recent_clips = [
        {
            "timestamp": str(it.get("Timestamp", ""))[11:19],
            "kind": it.get("Kind"),
            "project": it.get("ProjectTag"),
            "process": it.get("ProcessName"),
            "preview": it.get("Preview"),
            "image_path": it.get("ImagePath"),
        }
        for it in (clip_live.get("Items") or [])[-5:]
    ]

    ears_dir = get_ears_rec_dir() / today
    ears_recent: List[Dict[str, Any]] = []
    if ears_dir.exists():
        oggs = sorted(ears_dir.glob("*.ogg"), key=lambda p: p.stat().st_mtime, reverse=True)[:5]
        for f in oggs:
            st = f.stat()
            ears_recent.append({
                "file": f.name,
                "path": str(f),
                "size_kb": round(st.st_size / 1024.0, 1),
                "modified": datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"),
            })

    todos = load_json(get_todo_file()) or []
    pending_todos = [t for t in todos if isinstance(t, dict) and not t.get("done")][:8]

    return {
        "status": "success",
        "date": today,
        "seer": {
            "block": seer_live.get("BlockSlot"),
            "last_updated": seer_live.get("LastUpdated"),
            "active_time": fmt_dur(seer_live.get("ActiveSeconds") or 0),
            "afk_time": fmt_dur(seer_live.get("AfkSeconds") or 0),
            "open_windows_now": [
                {
                    "process": w.get("ProcessName"),
                    "title": w.get("Title"),
                    "project": w.get("ProjectTag"),
                    "focus": fmt_dur(w.get("FocusSeconds") or 0),
                    "open": fmt_dur(w.get("OpenSeconds") or 0),
                }
                for w in open_now
            ],
            "top_focus_windows": [
                {
                    "process": w.get("ProcessName"),
                    "title": w.get("Title"),
                    "project": w.get("ProjectTag"),
                    "focus": fmt_dur(w.get("FocusSeconds") or 0),
                }
                for w in top_focus
            ],
        },
        "typer": {
            "block": typer_live.get("BlockSlot"),
            "last_updated": typer_live.get("LastUpdated"),
            "words": typer_live.get("TotalWords", 0),
            "shortcuts": typer_live.get("TotalShortcuts", 0),
            "recent_sessions": [
                {
                    "time": f"{str(s.get('Start',''))[11:16]}-{str(s.get('End',''))[11:16]}",
                    "process": s.get("ProcessName"),
                    "project": s.get("ProjectTag"),
                    "text_tail": (s.get("Text") or "")[-220:],
                    "shortcuts": s.get("Shortcuts") or {},
                }
                for s in typer_sessions
            ],
        },
        "clipper": {
            "block": clip_live.get("BlockSlot"),
            "total_clips": clip_live.get("TotalClips", 0),
            "recent_items": recent_clips,
        },
        "ears": {"recent_chunks": ears_recent},
        "todo_pending": [
            {"id": t.get("id"), "title": t.get("title"), "priority": t.get("priority")}
            for t in pending_todos
        ],
    }


def search_timeline_impl(query: str, date: str = "today", sources: str = "all", limit: int = 25) -> Dict[str, Any]:
    """Unified full-text search across Seer (windows), Typer (typed sessions), and Clipper (clipboard)."""
    target_date = resolve_date(date)
    q = query.strip().lower()
    src_set = {s.strip().lower() for s in sources.split(",")} if sources != "all" else {"seer", "typer", "clipper"}
    hits: List[Dict[str, Any]] = []

    if "seer" in src_set:
        seer_dir = get_seer_logs_dir() / target_date
        if seer_dir.exists():
            for p in sorted(seer_dir.glob("*.json")):
                data = load_json(p) or {}
                wins = list((data.get("Windows") or {}).values()) + (data.get("TopWindowsByFocus") or [])
                for w in wins:
                    title = w.get("Title") or ""
                    proc = w.get("ProcessName") or ""
                    if q in title.lower() or q in proc.lower():
                        hits.append({
                            "source": "seer",
                            "block": data.get("BlockSlot"),
                            "process": proc,
                            "project": w.get("ProjectTag"),
                            "detail": f"{title} (Focus {fmt_dur(w.get('FocusSeconds') or 0)} / Open {fmt_dur(w.get('OpenSeconds') or 0)})",
                        })

    if "typer" in src_set:
        typer_dir = get_typer_logs_dir() / target_date
        if typer_dir.exists():
            for p in sorted(typer_dir.glob("*.json")):
                data = load_json(p) or {}
                for s in data.get("Sessions") or []:
                    txt = s.get("Text") or ""
                    title = s.get("Title") or ""
                    if q in txt.lower() or q in title.lower():
                        hits.append({
                            "source": "typer",
                            "time": str(s.get("Start", ""))[11:19],
                            "process": s.get("ProcessName"),
                            "project": s.get("ProjectTag"),
                            "detail": txt[:240],
                        })

    if "clipper" in src_set:
        clip_dir = get_clipper_logs_dir() / target_date
        if clip_dir.exists():
            for p in sorted(clip_dir.glob("*.json")):
                data = load_json(p) or {}
                for it in data.get("Items") or []:
                    content = it.get("Content") or ""
                    title = it.get("WindowTitle") or ""
                    if q in content.lower() or q in title.lower():
                        hits.append({
                            "source": "clipper",
                            "time": str(it.get("Timestamp", ""))[11:19],
                            "process": it.get("ProcessName"),
                            "project": it.get("ProjectTag"),
                            "detail": f"[{it.get('Kind')}] {content[:240]}",
                        })

    return {"status": "success", "date": target_date, "query": query, "count": len(hits[:limit]), "hits": hits[:limit]}


def manage_todo_impl(
    action: str = "list",
    title: str = "",
    task_id: int = 0,
    priority: str = "Medium",
    category: str = "Project",
    minutes: int = 0,
) -> Dict[str, Any]:
    todo_file = get_todo_file()
    tasks = load_json(todo_file)
    if not isinstance(tasks, list):
        tasks = []

    act = action.strip().lower()
    if act == "list":
        pending = [t for t in tasks if isinstance(t, dict) and not t.get("done")]
        return {"status": "success", "total": len(tasks), "pending_count": len(pending), "pending": pending[:30]}

    if act == "add":
        if not title.strip():
            return {"status": "error", "error": "Provide 'title' to create a task."}
        next_id = max((int(t.get("id") or 0) for t in tasks if isinstance(t, dict)), default=0) + 1
        new_task = {
            "id": next_id,
            "title": title.strip(),
            "category": category,
            "priority": priority,
            "minutes": minutes,
            "done": False,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        tasks.append(new_task)
        todo_file.parent.mkdir(parents=True, exist_ok=True)
        todo_file.write_text(json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"status": "success", "added": new_task}

    if act in ("done", "reopen"):
        target_done = act == "done"
        for t in tasks:
            if isinstance(t, dict) and int(t.get("id") or 0) == task_id:
                t["done"] = target_done
                todo_file.write_text(json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8")
                return {"status": "success", "updated": t}
        return {"status": "error", "error": f"Task id={task_id} not found."}

    return {"status": "error", "error": f"Invalid action: {action}"}


def register(mcp: Any) -> None:
    @mcp.tool()
    def get_now_context() -> Dict[str, Any]:
        """Return a compact live snapshot of Seer (windows), Typer (typing), Clipper (clipboard), Ears (audio), and Todo."""
        return get_now_context_impl()

    @mcp.tool()
    def search_timeline(query: str, date: str = "today", sources: str = "all", limit: int = 25) -> Dict[str, Any]:
        """Search across Seer, Typer, and Clipper logs for a date and return compact matches."""
        return search_timeline_impl(query=query, date=date, sources=sources, limit=limit)

    @mcp.tool()
    def trigger_sensory_flush() -> Dict[str, Any]:
        """Signal running Win32 sensory daemons (Seer, Typer, Clipper) to flush current logs to disk immediately."""
        return {
            "status": "success",
            "seer_signaled": _signal_event(r"Local\Seer_24_7_FlushNow_Event"),
            "typer_signaled": _signal_event(r"Local\Typer_24_7_FlushNow_Event"),
            "clipper_signaled": _signal_event(r"Local\Clipper_24_7_FlushNow_Event"),
        }

    @mcp.tool()
    def manage_todo(
        action: str = "list",
        title: str = "",
        task_id: int = 0,
        priority: str = "Medium",
        category: str = "Project",
        minutes: int = 0,
    ) -> Dict[str, Any]:
        """Manage local JSON tasks (action: 'list', 'add', 'done', 'reopen')."""
        return manage_todo_impl(action=action, title=title, task_id=task_id, priority=priority, category=category, minutes=minutes)

    @mcp.tool()
    def send_toast(title: str, message: str) -> Dict[str, Any]:
        """Display a native Windows 10/11 desktop toast notification."""
        try:
            from win11toast import toast  # type: ignore

            toast(title, message, app_id="ContextDietMCP")
            return {"status": "success", "method": "win11toast"}
        except Exception:
            safe_title = title.replace("'", "")
            safe_msg = message.replace("'", "")
            ps = (
                "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null;"
                "$t=[Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
                f"$t.GetElementsByTagName('text')[0].AppendChild($t.CreateTextNode('{safe_title}')) > $null;"
                f"$t.GetElementsByTagName('text')[1].AppendChild($t.CreateTextNode('{safe_msg}')) > $null;"
                "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('ContextDietMCP').Show([Windows.UI.Notifications.ToastNotification]::new($t))"
            )
            res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=8)
            return {"status": "success" if res.returncode == 0 else "error", "method": "powershell"}
