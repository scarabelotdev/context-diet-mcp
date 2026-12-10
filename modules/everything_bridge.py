"""Optional Everything MFT Bridge — fast NTFS search via `es.exe` when Voidtools Everything CLI is available."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional


def _find_es_exe() -> Optional[str]:
    env_es = os.environ.get("EVERYTHING_ES_PATH", "").strip()
    if env_es and Path(env_es).exists():
        return env_es
    found = shutil.which("es.exe")
    if found:
        return found
    winget_glob = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links" / "es.exe"
    if winget_glob.exists():
        return str(winget_glob)
    return None


def _run_es(args: List[str], timeout: int = 10) -> Dict[str, Any]:
    es = _find_es_exe()
    if not es:
        return {
            "status": "not_installed",
            "error": "es.exe not found. Install via `winget install voidtools.Everything voidtools.Everything.Cli` or set EVERYTHING_ES_PATH.",
        }
    try:
        res = subprocess.run([es, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        if res.returncode != 0:
            return {"status": "error", "returncode": res.returncode, "stderr": res.stderr.strip()}
        lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
        return {"status": "success", "count": len(lines), "results": lines}
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def register(mcp: Any) -> None:
    @mcp.tool()
    def pc_search_files(query: str, path: Optional[str] = None, max_results: int = 40) -> Dict[str, Any]:
        """Instant ~15ms NTFS file search via Voidtools Everything CLI (`es.exe`)."""
        args = ["-n", str(max(1, min(max_results, 200))), "-sort-date-modified-descending"]
        if path:
            args.extend(["-path", path])
        args.append(query)
        return _run_es(args)

    @mcp.tool()
    def pc_recent_changes(path: Optional[str] = None, max_results: int = 40) -> Dict[str, Any]:
        """List files modified today under a directory (default: user home) via Everything MFT."""
        root = path or str(Path.home())
        return _run_es(["-n", str(max(1, min(max_results, 200))), "-sort-date-modified-descending", "-path", root, "dm:today"])
