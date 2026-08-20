"""Writing statistics. Headings are counted separately, like the reference app."""

from __future__ import annotations

from core.domain import BlockKind, Document, Stats

_HEADING_KINDS = {BlockKind.H1, BlockKind.H2, BlockKind.H3}
_WORDS_PER_MINUTE = 200


def _word_count(text: str) -> int:
    return len(text.split())


def compute_stats(doc: Document) -> Stats:
    body_words = 0
    heading_words = 0
    characters = 0
    for block in doc.blocks:
        characters += len(block.text)
        if block.kind in _HEADING_KINDS:
            heading_words += _word_count(block.text)
        else:
            body_words += _word_count(block.text)
    return Stats(
        words=body_words,
        heading_words=heading_words,
        characters=characters,
        blocks=len(doc.blocks),
        reading_minutes=round((body_words + heading_words) / _WORDS_PER_MINUTE, 1),
    )
