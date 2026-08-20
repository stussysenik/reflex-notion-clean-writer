# Clean Writer — Reflex rebuild

A Notion-style, block-based rebuild of [clean-writer.mxzou.com](https://clean-writer.mxzou.com)
(`stussysenik/clean-writer`) in pure Python with [Reflex](https://reflex.dev).
Headless by construction: all behavior lives in a UI-free core, consumed by two
interchangeable skins — the Reflex web app and an MCP server.

## Architecture

```
core/                    ← headless. Zero reflex imports. The whole app lives here.
├── domain/models.py       Immutable Pydantic models (Document, Block, Theme, Stats).
│                          Every mutation returns a new copy — DOP, no in-place state.
├── machines/              xstate-semantics statechart: plain-data machine config +
│   ├── interpreter.py     a pure `send(machine, state, event) -> Transition` fn.
│   └── editor.py          drafting ⇄ typewriter; typewriter rejects edits to any
│                          block but the last ("forward-only" writing).
└── services/
    ├── stats.py           Word/char/reading-time (headings counted separately).
    ├── markdown.py        Blocks → .md export.
    ├── store.py           Atomic JSON persistence (~/.clean-writer/documents.json,
    │                      override with CLEAN_WRITER_DB). Shared by UI and MCP.
    └── ai.py              DSPy seam (WritingFeedback signature) — optional at runtime.

cleanwriter/             ← Reflex skin. Dumb components dispatch intents; UI = f(state).
├── state.py               The single rx.State adapter over core.
├── theme.py               4 theme presets as data (classic, paper, midnight, terminal).
└── components/            sidebar (docs, themes), editor (blocks), chrome (bars).

mcp_server/server.py     ← MCP skin. FastMCP tools (create/get/update/export/stats)
                           over the same store — an agent edits, the UI renders it
                           (↻ in the sidebar reloads from disk).
```

Dependency arrow points one way: `cleanwriter → core ← mcp_server`. `core` imports nothing above it.

## Run

```bash
uv sync
uv run reflex run          # app at http://localhost:3000
uv run pytest              # headless core test suite
```

### MCP server

`.mcp.json` registers the server for Claude Code. It speaks stdio:

```bash
.venv/bin/python mcp_server/server.py
```

Tools: `list_documents`, `create_document`, `get_document`, `append_block`,
`update_block`, `delete_block`, `delete_document`, `get_stats`, `export_markdown`.

### DSPy

```python
import dspy
dspy.configure(lm=dspy.LM("openai/gpt-4o-mini"))  # or any LiteLLM target
from core.services.ai import writing_feedback
```

## PWA

Installable (manifest + service worker + icons). The service worker caches the
app shell; live editing is server-driven over websocket, so offline gives you
the installed shell, not offline editing. For a true native/offline build the
seam is `core/` — it would compile unchanged under a local-first shell.

## Deliberate v1 scope

Typewriter mode is enforced at **block granularity** (only the last block is
writable) — an honest server-driven interpretation of the original's
disabled-backspace forward-only mode. Not ported (yet, by design): Shiki
highlighting, part-of-speech coloring, song mode, drag-reorder, the other five
themes. The seams for all of them are `BlockKind`, `core/services/`, and
`cleanwriter/theme.py`.
