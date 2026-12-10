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

> **在将桌面遥测日志、浏览器 SQLite 历史、系统内存状态、本地知识图谱与 6 小时工作摘要送入大模型前，压缩 15x–1,500x 的轻量 MCP 服务器。**

![context-diet-mcp preview](assets/preview.png)

---

## Token 压缩效果对比

| 数据源 | 直接读取原始文件 | `context-diet-mcp` 返回 | 压缩倍率 |
| :--- | :--- | :--- | :--- |
| 每日窗口 + 输入 + 剪贴板日志 | ~450 KB – 2.4 MB | ~2.5 KB (`get_now_context`) | **180x – 960x** |
| Chromium `History` SQLite 数据库 | 15 MB – 60 MB | ~3 KB (`get_recent_urls`) | **1,500x+** |
| 6 小时多源工作汇总包 | ~1.2 MB | ~6 KB (`build_6h_digest_bundle`) | **200x** |
| 本地 `graph.json` 知识图谱 | 1 MB – 28 MB | ~1.5 KB (`brain_query` / `brain_path`) | **600x+** |

---

## 快速开始与测试

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt
python server.py --modules all
pytest -v
```

支持通过 `--modules sensory,browser,pulse` 按需加载模块（可选：`sensory`、`browser`、`pulse`、`everything`、`brain`、`cortex`）。

## 开源协议

[MIT](LICENSE)
