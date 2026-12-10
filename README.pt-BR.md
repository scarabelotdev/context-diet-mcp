<p align="right">
  <a href="./README.md"><img src="./assets/flags/us.svg" width="16" align="absmiddle" alt="EN" /> EN</a>
  &nbsp;·&nbsp;
  <img src="./assets/flags/br.svg" width="16" align="absmiddle" alt="PT-BR" /> <strong>PT-BR</strong>
  &nbsp;·&nbsp;
  <a href="./README.ja.md"><img src="./assets/flags/jp.svg" width="16" align="absmiddle" alt="日本語" /> 日本語</a>
  &nbsp;·&nbsp;
  <a href="./README.zh-CN.md"><img src="./assets/flags/cn.svg" width="16" align="absmiddle" alt="中文" /> 中文</a>
</p>

# context-diet-mcp

> **Comprima telemetria bruta de desktop, histórico do navegador, vitais de sistema, grafos de conhecimento e digests de 6 horas em 15x–1.500x antes de enviá-los para agentes LLM via MCP.**

![context-diet-mcp preview](assets/preview.png)

Agentes de código desperdiçam janelas inteiras de contexto lendo JSONs brutos de telemetria, bancos SQLite de navegador ou grafos gigantes. O **`context-diet-mcp`** agrega e reduz tudo em payloads determinísticos e mínimos de tokens.

---

## Impacto Real na Compressão de Tokens

| Fonte de Dados | Leitura Bruta em Disco | Payload `context-diet-mcp` | Compressão |
| :--- | :--- | :--- | :--- |
| Logs diários de janelas + digitação + clipboard | ~450 KB – 2.4 MB JSON | ~2.5 KB (`get_now_context`) | **~180x – 960x** |
| Banco SQLite `History` do Chromium | 15 MB – 60 MB binário | ~3 KB (`get_recent_urls`) | **~1.500x+** |
| Bloco de trabalho de 6h (5 fontes) | ~1.2 MB | ~6 KB (`build_6h_digest_bundle`) | **~200x** |
| Grafo local `graph.json` | 1 MB – 28 MB JSON | ~1.5 KB (`brain_query` / `brain_path`) | **~600x+** |

---

## Início Rápido

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt
python server.py --modules all
```

### Isolamento Seletivo de Módulos
```powershell
python server.py --modules sensory,browser,pulse
```
Módulos disponíveis: `sensory`, `browser`, `pulse`, `everything`, `brain`, `cortex`.

### Testes Automatizados
```powershell
pytest -v
```

## Licença

[MIT](LICENSE)
