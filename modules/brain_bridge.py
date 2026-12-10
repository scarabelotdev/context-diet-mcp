"""Generic Local Knowledge Graph Bridge — BFS query, shortest path, and summary over graph.json."""

from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any, Dict, List

from modules import get_brain_graph_dir, load_json


def _load_graph(graph_dir: Path | None = None) -> Dict[str, Any] | None:
    target = (graph_dir or get_brain_graph_dir()) / "graph.json"
    data = load_json(target)
    return data if isinstance(data, dict) else None


def brain_query_impl(query: str, max_nodes: int = 12, graph_dir: Path | None = None) -> Dict[str, Any]:
    g = _load_graph(graph_dir)
    if not g:
        return {"status": "not_configured", "hint": "Set BRAIN_GRAPH_DIR to a directory containing a Graphify/NetworkX graph.json."}

    q = query.strip().lower()
    nodes = g.get("nodes") or []
    links = g.get("links") or g.get("edges") or []

    matched = [
        n for n in nodes
        if q in str(n.get("id", "")).lower()
        or q in str(n.get("label", "")).lower()
        or q in str(n.get("source_file", "")).lower()
    ][:max_nodes]
    matched_ids = {n.get("id") for n in matched}

    related_edges = [
        {
            "source": e.get("source"),
            "target": e.get("target"),
            "relation": e.get("relation") or e.get("label") or "related",
        }
        for e in links
        if e.get("source") in matched_ids or e.get("target") in matched_ids
    ][: max_nodes * 2]

    return {
        "status": "success",
        "query": query,
        "matched_nodes": [
            {"id": n.get("id"), "label": n.get("label"), "source_file": n.get("source_file")}
            for n in matched
        ],
        "edges": related_edges,
    }


def brain_path_impl(node_a: str, node_b: str, graph_dir: Path | None = None) -> Dict[str, Any]:
    g = _load_graph(graph_dir)
    if not g:
        return {"status": "not_configured", "hint": "Set BRAIN_GRAPH_DIR to a directory containing graph.json."}

    nodes = g.get("nodes") or []
    links = g.get("links") or g.get("edges") or []
    adj: Dict[str, List[str]] = {}
    for e in links:
        s, t = str(e.get("source", "")), str(e.get("target", ""))
        adj.setdefault(s, []).append(t)
        adj.setdefault(t, []).append(s)

    def _find_id(term: str) -> str | None:
        low = term.strip().lower()
        for n in nodes:
            nid = str(n.get("id", ""))
            lbl = str(n.get("label", ""))
            if low == nid.lower() or low == lbl.lower() or low in lbl.lower() or low in nid.lower():
                return nid
        return None

    start = _find_id(node_a)
    goal = _find_id(node_b)
    if not start or not goal:
        return {"status": "not_found", "start_resolved": start, "goal_resolved": goal}

    q: deque[list[str]] = deque([[start]])
    seen = {start}
    while q:
        path = q.popleft()
        cur = path[-1]
        if cur == goal:
            return {"status": "success", "hops": len(path) - 1, "path": path}
        for nxt in adj.get(cur, []):
            if nxt not in seen:
                seen.add(nxt)
                q.append(path + [nxt])

    return {"status": "no_path", "start": start, "goal": goal}


def brain_summary_impl(graph_dir: Path | None = None) -> Dict[str, Any]:
    g = _load_graph(graph_dir)
    if not g:
        return {"status": "not_configured", "hint": "Set BRAIN_GRAPH_DIR to a directory containing graph.json."}

    nodes = g.get("nodes") or []
    links = g.get("links") or g.get("edges") or []
    degree: Dict[str, int] = {}
    for e in links:
        s, t = str(e.get("source", "")), str(e.get("target", ""))
        degree[s] = degree.get(s, 0) + 1
        degree[t] = degree.get(t, 0) + 1

    label_map = {str(n.get("id", "")): str(n.get("label") or n.get("id")) for n in nodes}
    top_hubs = sorted(degree.items(), key=lambda kv: -kv[1])[:10]
    return {
        "status": "success",
        "node_count": len(nodes),
        "edge_count": len(links),
        "top_hubs": [{"id": k, "label": label_map.get(k, k), "degree": v} for k, v in top_hubs],
    }


def register(mcp: Any) -> None:
    @mcp.tool()
    def brain_query(query: str, max_nodes: int = 12) -> Dict[str, Any]:
        """Query a local Graphify/NetworkX knowledge graph (graph.json) and return a compact scoped subgraph."""
        return brain_query_impl(query=query, max_nodes=max_nodes)

    @mcp.tool()
    def brain_summary() -> Dict[str, Any]:
        """Return node/edge counts and top hub nodes from the configured local knowledge graph."""
        return brain_summary_impl()

    @mcp.tool()
    def brain_path(node_a: str, node_b: str) -> Dict[str, Any]:
        """Find the shortest semantic path between two nodes in the local knowledge graph."""
        return brain_path_impl(node_a=node_a, node_b=node_b)
