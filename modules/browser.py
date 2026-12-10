"""Read-only Browser History Reader (Chrome, Edge, Brave, Thorium) via atomic temporary SQLite snapshot."""

from __future__ import annotations

import os
import shutil
import sqlite3
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List


def get_browser_histories() -> Dict[str, Path]:
    custom = os.environ.get("BROWSER_HISTORY_PATHS", "").strip()
    if custom:
        mapping: Dict[str, Path] = {}
        for entry in custom.split(";"):
            if "=" in entry:
                k, v = entry.split("=", 1)
                mapping[k.strip().lower()] = Path(v.strip()).expanduser()
        if mapping:
            return mapping

    local_app_data = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
    return {
        "chrome": local_app_data / "Google" / "Chrome" / "User Data" / "Default" / "History",
        "edge": local_app_data / "Microsoft" / "Edge" / "User Data" / "Default" / "History",
        "brave": local_app_data / "BraveSoftware" / "Brave-Browser" / "User Data" / "Default" / "History",
        "thorium": local_app_data / "Thorium" / "User Data" / "Default" / "History",
    }


WEBKIT_EPOCH = datetime(1601, 1, 1)


def _webkit_to_local_str(us: int) -> tuple[datetime | None, str]:
    if not us:
        return None, ""
    try:
        utc_dt = WEBKIT_EPOCH + timedelta(microseconds=int(us))
        local_dt = utc_dt.replace(tzinfo=timezone.utc).astimezone().replace(tzinfo=None)
        return local_dt, local_dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return None, ""


def _query_browser_db(browser_name: str, db_path: Path, since_hours: int, query: str | None, limit: int) -> List[Dict[str, Any]]:
    if not db_path.exists():
        return []

    fd, tmp_path = tempfile.mkstemp(prefix=f"context_diet_{browser_name}_", suffix=".sqlite")
    os.close(fd)
    try:
        shutil.copy2(db_path, tmp_path)
        conn = sqlite3.connect(tmp_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cutoff_utc = datetime.now(timezone.utc) - timedelta(hours=since_hours)
        cutoff_webkit = int((cutoff_utc.replace(tzinfo=None) - WEBKIT_EPOCH).total_seconds() * 1_000_000)

        if query:
            like = f"%{query}%"
            sql = (
                "SELECT url, title, visit_count, last_visit_time FROM urls "
                "WHERE last_visit_time >= ? AND (url LIKE ? OR title LIKE ?) "
                "ORDER BY last_visit_time DESC LIMIT ?"
            )
            rows = cur.execute(sql, (cutoff_webkit, like, like, limit)).fetchall()
        else:
            sql = (
                "SELECT url, title, visit_count, last_visit_time FROM urls "
                "WHERE last_visit_time >= ? "
                "ORDER BY last_visit_time DESC LIMIT ?"
            )
            rows = cur.execute(sql, (cutoff_webkit, limit)).fetchall()

        results = []
        for r in rows:
            dt_local, ts_str = _webkit_to_local_str(r["last_visit_time"])
            results.append({
                "browser": browser_name,
                "visited_at": ts_str,
                "title": (r["title"] or "")[:140],
                "url": r["url"],
                "visit_count": r["visit_count"],
                "_sort_ts": dt_local.isoformat() if dt_local else "",
            })
        conn.close()
        return results
    except Exception:
        return []
    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass


def register(mcp: Any) -> None:
    @mcp.tool()
    def get_recent_urls(limit: int = 25, browser: str = "all", hours: int = 6) -> Dict[str, Any]:
        """Read recently visited URLs and titles from Chromium browsers via an atomic read-only SQLite copy."""
        histories = get_browser_histories()
        b_key = browser.strip().lower()
        targets = histories.items() if b_key == "all" else [(b_key, histories.get(b_key))]
        items: List[Dict[str, Any]] = []
        for name, path in targets:
            if path:
                items.extend(_query_browser_db(name, path, since_hours=max(1, hours), query=None, limit=max(1, min(limit, 100))))

        items.sort(key=lambda x: x.get("_sort_ts") or "", reverse=True)
        for it in items:
            it.pop("_sort_ts", None)
        return {"status": "success", "hours": hours, "count": len(items[:limit]), "urls": items[:limit]}

    @mcp.tool()
    def search_browser_history(query: str, limit: int = 30, days: int = 7) -> Dict[str, Any]:
        """Search recent Chromium browser history by keyword without locking the live database."""
        histories = get_browser_histories()
        items: List[Dict[str, Any]] = []
        for name, path in histories.items():
            items.extend(_query_browser_db(name, path, since_hours=max(1, days) * 24, query=query, limit=max(1, min(limit, 100))))
        items.sort(key=lambda x: x.get("_sort_ts") or "", reverse=True)
        for it in items:
            it.pop("_sort_ts", None)
        return {"status": "success", "query": query, "days": days, "count": len(items[:limit]), "urls": items[:limit]}
