"""Blocks -> Markdown export."""

from __future__ import annotations

from core.domain import Block, BlockKind, Document

_PREFIX = {
    BlockKind.H1: "# ",
    BlockKind.H2: "## ",
    BlockKind.H3: "### ",
}


def _render(block: Block) -> str:
    if block.kind == BlockKind.TODO:
        mark = "x" if block.checked else " "
        return f"- [{mark}] {block.text}"
    if block.kind == BlockKind.CODE:
        return f"```\n{block.text}\n```"
    return _PREFIX.get(block.kind, "") + block.text


def to_markdown(doc: Document) -> str:
    lines = [f"# {doc.title}"] if doc.title else []
    lines.extend(_render(b) for b in doc.blocks)
    return "\n\n".join(lines).rstrip() + "\n"
