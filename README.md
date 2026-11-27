# Clean Writer — Reflex rebuild

A Notion-style editor whose entire behaviour lives in a core that never imports Reflex.

**Reviewed 2026-11-27** · 2026-08-20 → 2026-08-20 · 1 commit

- **What it is** — A block-based rewrite of clean-writer.mxzou.com with a Reflex web skin and an MCP server skin.
- **Focus** — One headless domain core that a human in a browser and an agent over stdio can both drive.
- **Learning outcome** — Edit documents from either surface against the same atomic JSON store and reload the UI from disk.
- **Innovation** — `core/` imports nothing above it; the web app and MCP server are interchangeable skins, so an agent's edit appears in the browser on reload.
- **Build** — one-day build, 1 commit

## Screenshots / evidence

No captured visual surface — vendored dependency logos are the only images; no app screenshot was captured.

## Run

```bash
uv sync
uv run reflex run          # app at http://localhost:3000
uv run pytest              # headless core test suite
.venv/bin/python mcp_server/server.py
```

## Details

- Forward-only writing is enforced at block granularity: only the last block stays writable.
- Immutable Pydantic models return new copies on every mutation; the statechart interpreter is a pure `send(machine, state, event) -> Transition`.
- Four themes are data in `cleanwriter/theme.py`; the service worker caches the installed shell only, so offline means no editing.
