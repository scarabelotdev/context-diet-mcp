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

**Comprima telemetria bruta do desktop, histórico de navegador, saúde de RAM, grafos de conhecimento e resumos de 6 horas em 15x–1.500x antes de enviá-los a agentes LLM via MCP.**

Agentes de IA estouram a janela de contexto quando leem logs JSON gigantes, bancos SQLite de 50 MB do Chrome ou grafos inteiros. O **context-diet-mcp** agrega e enxuga os dados localmente em payloads JSON mínimos e determinísticos.

![context-diet-mcp preview](assets/preview.png)

---

## Impacto Real na Compressão de Tokens

Comparação entre ler os dados brutos no disco versus consultar o servidor MCP modular:

| Fonte de Dados | Leitura Bruta em Disco | Payload `context-diet-mcp` | Compressão |
| :--- | :--- | :--- | :--- |
| Logs diários de janelas + digitação + clipboard | ~450 KB – 2,4 MB JSON | ~2,5 KB (`get_now_context`) | **~180x – 960x** |
| Banco SQLite `History` do Chromium | 15 MB – 60 MB binário | ~3 KB (`get_recent_urls`) | **~1.500x+** |
| Bloco consolidado de 6 horas | ~1,2 MB em 5 fontes | ~6 KB (`build_6h_digest_bundle`) | **~200x** |
| Grafo local `graph.json` | 1 MB – 28 MB JSON | ~1,5 KB (`brain_query` / `brain_path`) | **~600x+** |
| RAM + processos + crashes | Dump WMI/EventLog inteiro | ~1,2 KB (`get_system_vitals`) | **~15x – 40x** |

---

## Arquitetura Modular

```mermaid
flowchart LR
    A["win-sensory-daemons\nSeer · Typer · Clipper · Ears"] --> M["context-diet-mcp\nModular Compression Server"]
    B["Chromium History\nAtomic Read-Only Copy"] --> M
    C["Windows Kernel / EventLog\nRAM · Crashes · Downloads"] --> M
    D["Local graph.json\nBFS & Shortest Path"] --> M
    E["Everything es.exe\n15ms NTFS Search"] --> M
    M -->|"15x-1500x Smaller JSON"| L["Claude / Cursor / Antigravity"]
```

- Ative apenas os módulos desejados com `--modules sensory,browser,pulse,everything,brain,cortex` para manter o uso de RAM mínimo.

---

## Referência de Ferramentas

| Módulo | Ferramenta | Descrição |
| :--- | :--- | :--- |
| `sensory` | `get_now_context` / `search_timeline` | Snapshot compacto de janelas, digitação, clipboard e tarefas |
| `browser` | `get_recent_urls` / `search_browser_history` | Leitura segura via cópia atômica sem travar o SQLite vivo |
| `pulse` | `get_system_vitals` / `check_recent_crashes` | Saúde de RAM (amigável a 8 GB), crashes e downloads |
| `everything` | `pc_search_files` / `pc_recent_changes` | Ponte opcional ~15 ms via `es.exe` |
| `brain` | `brain_query` / `brain_path` | Consultas de subgrafo BFS e menor caminho em `graph.json` |
| `cortex` | `build_6h_digest_bundle` | Pacote único consolidando todas as fontes em blocos de 6h |

---

## Início Rápido

```powershell
git clone https://github.com/scarabelotdev/context-diet-mcp.git
cd context-diet-mcp
pip install -r requirements.txt
python server.py --modules all
pytest -v
```

---

## Integração

Combina diretamente com [`win-sensory-daemons`](https://github.com/scarabelotdev/win-sensory-daemons) e [`everything-mft-mcp`](https://github.com/scarabelotdev/everything-mft-mcp). Configure `CONTEXT_DIET_HOME` via variável de ambiente.

---

## Testes & Diagnóstico

Rode `pytest -v` (4 testes cobrindo compressão, sanitização e snapshot de histórico).

---

## Licença

Licença MIT — veja [LICENSE](LICENSE).
