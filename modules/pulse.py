"""System Vitals (Pulse) — RAM budget monitoring, top heavy processes, recent crashes, and Downloads."""

from __future__ import annotations

import ctypes
import json
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List

from modules import get_base_home, get_downloads_dir


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def _get_memory_stats() -> Dict[str, Any]:
    if os.name != "nt":
        return {"ram_total_gb": 0, "ram_used_gb": 0, "ram_free_gb": 0, "ram_load_pct": 0, "ram_alert": "UNSUPPORTED_OS"}
    mem = MEMORYSTATUSEX()
    mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    gb = 1024 ** 3
    total_gb = round(mem.ullTotalPhys / gb, 2)
    avail_gb = round(mem.ullAvailPhys / gb, 2)
    used_gb = round((mem.ullTotalPhys - mem.ullAvailPhys) / gb, 2)
    return {
        "ram_total_gb": total_gb,
        "ram_used_gb": used_gb,
        "ram_free_gb": avail_gb,
        "ram_load_pct": int(mem.dwMemoryLoad),
        "ram_alert": "CRITICAL (< 1.2 GB free)" if avail_gb < 1.2 else ("WARNING (< 2.0 GB free)" if avail_gb < 2.0 else "OK"),
    }


def _get_top_processes(limit: int = 12) -> List[Dict[str, Any]]:
    ps_cmd = (
        f"Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First {limit} "
        "ProcessName, Id, @{N='MB';E={[math]::Round($_.WorkingSet64/1MB,1)}} | ConvertTo-Json -Compress"
    )
    try:
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=8)
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            return data if isinstance(data, list) else [data]
    except Exception:
        pass
    return []


def register(mcp: Any) -> None:
    @mcp.tool()
    def get_system_vitals() -> Dict[str, Any]:
        """Return physical RAM usage/alerts, free disk space on the system drive, and top memory processes."""
        mem = _get_memory_stats()
        drive = os.environ.get("SystemDrive", "C:") + os.sep
        disk = shutil.disk_usage(drive)
        gb = 1024 ** 3
        return {
            "status": "success",
            **mem,
            "disk_free_gb": round(disk.free / gb, 2),
            "disk_total_gb": round(disk.total / gb, 2),
            "top_processes": _get_top_processes(12),
        }

    @mcp.tool()
    def check_recent_crashes(hours: int = 24) -> Dict[str, Any]:
        """Inspect recent CrashDumps, daemon error logs, and Windows Application Event Log errors."""
        cutoff = datetime.now() - timedelta(hours=max(1, hours))
        found_files: List[Dict[str, Any]] = []

        local_app_data = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
        base = get_base_home()
        dump_dirs = [
            local_app_data / "CrashDumps",
            base / "seer",
            base / "typer",
            base / "clipper",
        ]
        for d in dump_dirs:
            if not d.exists():
                continue
            for p in d.iterdir():
                if not p.is_file():
                    continue
                if p.suffix.lower() in (".dmp", ".log") and (
                    "crash" in p.name.lower() or "error" in p.name.lower() or p.suffix.lower() == ".dmp"
                ):
                    st = p.stat()
                    mt = datetime.fromtimestamp(st.st_mtime)
                    if mt >= cutoff:
                        found_files.append({
                            "path": str(p),
                            "size_kb": round(st.st_size / 1024.0, 1),
                            "modified": mt.strftime("%Y-%m-%d %H:%M:%S"),
                        })

        event_errors: List[Dict[str, Any]] = []
        ps_evt = (
            f"$c=(Get-Date).AddHours(-{max(1, hours)}); "
            "Get-WinEvent -FilterHashtable @{LogName='Application'; Level=2; StartTime=$c} -MaxEvents 8 -ErrorAction SilentlyContinue | "
            "Select-Object TimeCreated, ProviderName, @{N='Msg';E={($_.Message -replace '\\s+',' ').Substring(0,[Math]::Min(180,$_.Message.Length))}} | "
            "ConvertTo-Json -Compress"
        )
        try:
            res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_evt], capture_output=True, text=True, timeout=10)
            if res.returncode == 0 and res.stdout.strip():
                parsed = json.loads(res.stdout)
                event_errors = parsed if isinstance(parsed, list) else [parsed]
        except Exception:
            pass

        return {
            "status": "success",
            "hours": hours,
            "crash_files": found_files,
            "app_event_errors": event_errors,
        }

    @mcp.tool()
    def get_recent_downloads(hours: int = 24, limit: int = 25) -> Dict[str, Any]:
        """List files created or modified recently in the user's Downloads directory."""
        dl_dir = get_downloads_dir()
        if not dl_dir.exists():
            return {"status": "error", "error": f"Downloads directory not found: {dl_dir}"}

        cutoff = datetime.now() - timedelta(hours=max(1, hours))
        files: List[Dict[str, Any]] = []
        for p in dl_dir.iterdir():
            if not p.is_file():
                continue
            st = p.stat()
            mt = datetime.fromtimestamp(st.st_mtime)
            if mt >= cutoff:
                files.append({
                    "name": p.name,
                    "path": str(p),
                    "ext": p.suffix.lower(),
                    "size_kb": round(st.st_size / 1024.0, 1),
                    "modified": mt.strftime("%Y-%m-%d %H:%M:%S"),
                })

        files.sort(key=lambda x: x["modified"], reverse=True)
        return {"status": "success", "hours": hours, "count": len(files[:limit]), "files": files[:limit]}
