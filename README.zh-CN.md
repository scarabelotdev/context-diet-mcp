<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> <strong>中文</strong>
</p>

# context-diet-mcp

**将原始桌面遥测、浏览器历史、系统内存、知识图谱与 6 小时摘要压缩 15–1,500 倍后再喂给 LLM Agent 的模块化 MCP 服务器。**

避免 AI 编程助手直接读取数兆 JSON 日志或 50 MB 浏览器 SQLite 数据库而撑爆上下文窗口，以确定性本地聚合输出极简 JSON。

![context-diet-mcp preview](assets/preview.png)

---

## Token 压缩实测

磁盘原始数据与 `context-diet-mcp` 输出体积对比：

| 数据源 | 原始磁盘读取 | `context-diet-mcp` 输出 | 压缩倍数 |
| :--- | :--- | :--- | :--- |
| 每日窗口 + 打字 + 剪贴板日志 | ~450 KB – 2.4 MB | ~2.5 KB（`get_now_context`） | **~180x – 960x** |
| Chromium `History` SQLite | 15 MB – 60 MB | ~3 KB（`get_recent_urls`） | **1,500x+** |
| 6 小时多源摘要包 | ~1.2 MB | ~6 KB（`build_6h_digest_bundle`） | **~200x** |
| 本地 `graph.json` 图谱 | 1 MB – 28 MB | ~1.5 KB（`brain_query`） | **600x+** |

---

## 模块化架构

```mermaid
flowchart LR
    A["win-sensory-daemons\nSeer · Typer · Clipper · Ears"] --> M["context-diet-mcp\nModular Compression Server"]
    B["Chromium History\nAtomic Read-Only Copy"] --> M
    C["Windows Kernel / EventLog\nRAM · Crashes · Downloads"] --> M
    D["Local graph.json\nBFS & Shortest Path"] --> M
    E["Everything es.exe\n15ms NTFS Search"] --> M
    M -->|"15x-1500x Smaller JSON"| L["Claude / Cursor / Antigravity"]
```

- 支持 `--modules sensory,browser,pulse` 按需加载，最大限度节省内存。

---

## 工具一览

| 模块 | 核心工具 | 说明 |
| :--- | :--- | :--- |
| `sensory` | `get_now_context` / `search_timeline` | 当前实时工作快照与时间线检索 |
| `browser` | `get_recent_urls` / `search_browser_history` | 原子只读副本查询浏览器历史不锁库 |
| `pulse` | `get_system_vitals` / `check_recent_crashes` | 8 GB 友好内存状态、崩溃与下载记录 |
| `brain` | `brain_query` / `brain_path` | 局部子图与最短语义路径检索 |
| `cortex` | `build_6h_digest_bundle` | 6 小时全感官汇总数据包 |

---

## 快速开始

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt
python server.py --modules all
pytest -v
```

---

## 生态协同

与 [`win-sensory-daemons`](https://github.com/scarabelotdev/win-sensory-daemons) 及 [`everything-mft-mcp`](https://github.com/scarabelotdev/everything-mft-mcp) 天生绝配。

---

## 运行测试

执行 `pytest -v` 验证全部 4 项自动化测试。

---

## 许可证

MIT 协议 — 详见 [LICENSE](LICENSE)。
