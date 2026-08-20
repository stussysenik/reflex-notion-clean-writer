"""MCP server over the same headless core the UI uses.

An agent connected to this server edits the same document store the Reflex
app renders — the app is the visual interface for these tools (press ↻ in
the sidebar to pick up agent edits).

Run: python mcp_server/server.py  (stdio transport)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp.server.fastmcp import FastMCP

from core.domain import Block, BlockKind, Document
from core.services import DocumentStore, compute_stats, to_markdown

mcp = FastMCP("clean-writer")
store = DocumentStore()


def _doc(doc_id: str) -> Document:
    doc = store.load(doc_id)
    if doc is None:
        raise ValueError(f"no document with id {doc_id!r}")
    return doc


@mcp.tool()
def list_documents() -> list[dict]:
    """List all documents (id, title, block count)."""
    return [
        {"id": d.id, "title": d.title, "blocks": len(d.blocks)} for d in store.load_all()
    ]


@mcp.tool()
def create_document(title: str = "Untitled") -> dict:
    """Create a new document and return it."""
    return store.save(Document(title=title)).model_dump(mode="json")


@mcp.tool()
def get_document(doc_id: str) -> dict:
    """Fetch a document with all its blocks."""
    return _doc(doc_id).model_dump(mode="json")


@mcp.tool()
def append_block(doc_id: str, text: str, kind: str = "text", checked: bool = False) -> dict:
    """Append a block. kind: text | h1 | h2 | h3 | todo | code."""
    block = Block(kind=BlockKind(kind), text=text, checked=checked)
    return store.save(_doc(doc_id).with_block_appended(block)).model_dump(mode="json")


@mcp.tool()
def update_block(
    doc_id: str,
    block_id: str,
    text: str | None = None,
    kind: str | None = None,
    checked: bool | None = None,
) -> dict:
    """Update any subset of a block's fields."""
    doc = _doc(doc_id)
    block = doc.block(block_id)
    if block is None:
        raise ValueError(f"no block with id {block_id!r} in document {doc_id!r}")
    update: dict = {}
    if text is not None:
        update["text"] = text
    if kind is not None:
        update["kind"] = BlockKind(kind)
    if checked is not None:
        update["checked"] = checked
    return store.save(
        doc.with_block_replaced(block.model_copy(update=update))
    ).model_dump(mode="json")


@mcp.tool()
def delete_block(doc_id: str, block_id: str) -> dict:
    """Remove a block from a document."""
    return store.save(_doc(doc_id).with_block_removed(block_id)).model_dump(mode="json")


@mcp.tool()
def delete_document(doc_id: str) -> str:
    """Delete a document entirely."""
    store.delete(doc_id)
    return f"deleted {doc_id}"


@mcp.tool()
def get_stats(doc_id: str) -> dict:
    """Word/character/reading-time statistics for a document."""
    return compute_stats(_doc(doc_id)).model_dump(mode="json")


@mcp.tool()
def export_markdown(doc_id: str) -> str:
    """Render a document as Markdown."""
    return to_markdown(_doc(doc_id))


if __name__ == "__main__":
    mcp.run()
