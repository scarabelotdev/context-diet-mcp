<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <a href="./README.pt-BR.md"><img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> PT-BR</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> <strong>日本語</strong>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# context-diet-mcp

**デスクトップログ・ブラウザ履歴・RAM 状況・知識グラフ・6 時間ダイジェストを 15〜1,500 倍圧縮して AI エージェントへ届けるモジュラー MCP サーバー。**

巨大な JSON ログや数十 MB の Chrome SQLite をそのまま LLM に渡す無駄を解消し、最小トークンの構造化 JSON だけを返します。

![context-diet-mcp preview](assets/preview.png)

---

## トークン圧縮効果

生ファイル読込と `context-diet-mcp` のサイズ比較：

| データソース | ディスク生データ | `context-diet-mcp` 出力 | 圧縮率 |
| :--- | :--- | :--- | :--- |
| 日次センサーログ | ~450 KB〜2.4 MB | ~2.5 KB（`get_now_context`） | **約 180〜960 倍** |
| Chromium `History` SQLite | 15 MB〜60 MB | ~3 KB（`get_recent_urls`） | **1,500 倍以上** |
| 6 時間統合ダイジェスト | ~1.2 MB | ~6 KB（`build_6h_digest_bundle`） | **約 200 倍** |
| ローカル `graph.json` | 1 MB〜28 MB | ~1.5 KB（`brain_query`） | **600 倍以上** |

---

## アーキテクチャ

```mermaid
flowchart LR
    A["win-sensory-daemons\nSeer · Typer · Clipper · Ears"] --> M["context-diet-mcp\nModular Compression Server"]
    B["Chromium History\nAtomic Read-Only Copy"] --> M
    C["Windows Kernel / EventLog\nRAM · Crashes · Downloads"] --> M
    D["Local graph.json\nBFS & Shortest Path"] --> M
    E["Everything es.exe\n15ms NTFS Search"] --> M
    M -->|"15x-1500x Smaller JSON"| L["Claude / Cursor / Antigravity"]
```

- `--modules sensory,browser,pulse` のように必要モジュールだけを有効化して RAM を節約できます。

---

## モジュール別ツール

| モジュール | 主なツール | 役割 |
| :--- | :--- | :--- |
| `sensory` | `get_now_context` / `search_timeline` | 現在の作業文脈・タイムライン検索 |
| `browser` | `get_recent_urls` / `search_browser_history` | ブラウザ履歴のロック回避読取 |
| `pulse` | `get_system_vitals` / `check_recent_crashes` | RAM・クラッシュ・ダウンロード監視 |
| `brain` | `brain_query` / `brain_path` | 知識グラフの部分抽出＆最短経路 |
| `cortex` | `build_6h_digest_bundle` | 6 時間全センサー統合バンドル |

---

## クイックスタート

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt
python server.py --modules all
pytest -v
```

---

## エコシステム連携

[`win-sensory-daemons`](https://github.com/scarabelotdev/win-sensory-daemons) および [`everything-mft-mcp`](https://github.com/scarabelotdev/everything-mft-mcp) とシームレスに連携します。

---

## テスト

`pytest -v` で全 4 件のユニットテストを実行できます。

---

## ライセンス

MIT License — 詳細は [LICENSE](LICENSE) を参照してください。
