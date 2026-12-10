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

> **デスクトップ計測ログ、ブラウザ履歴 SQLite、システム状態、知識グラフ、6 時間ダイジェストを 15x〜1,500x 圧縮して LLM エージェントへ届ける MCP サーバー。**

![context-diet-mcp preview](assets/preview.png)

---

## トークン圧縮効果

| データソース | 生データ直接読み込み | `context-diet-mcp` 出力 | 圧縮率 |
| :--- | :--- | :--- | :--- |
| ウィンドウ・入力・クリップボードログ | ~450 KB – 2.4 MB | ~2.5 KB (`get_now_context`) | **180x – 960x** |
| Chromium `History` SQLite DB | 15 MB – 60 MB | ~3 KB (`get_recent_urls`) | **1,500x+** |
| 6 時間マルチソース要約 | ~1.2 MB | ~6 KB (`build_6h_digest_bundle`) | **200x** |
| ローカル知識グラフ (`graph.json`) | 1 MB – 28 MB | ~1.5 KB (`brain_query` / `brain_path`) | **600x+** |

---

## クイックスタート & テスト

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt
python server.py --modules all
pytest -v
```

利用可能モジュール: `sensory`, `browser`, `pulse`, `everything`, `brain`, `cortex`（`--modules` で個別有効化可能）。

## ライセンス

[MIT](LICENSE)
