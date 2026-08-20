"""Immutable domain models. Pure data — no I/O, no framework imports.

Every mutation returns a new copy (`model_copy`); nothing mutates in place.
"""

from __future__ import annotations

import uuid
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


def new_id() -> str:
    return uuid.uuid4().hex[:12]


class BlockKind(str, Enum):
    TEXT = "text"
    H1 = "h1"
    H2 = "h2"
    H3 = "h3"
    TODO = "todo"
    CODE = "code"


class Block(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str = Field(default_factory=new_id)
    kind: BlockKind = BlockKind.TEXT
    text: str = ""
    checked: bool = False  # meaningful only for TODO


class Document(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str = Field(default_factory=new_id)
    title: str = "Untitled"
    blocks: tuple[Block, ...] = ()

    def with_block_appended(self, block: Block) -> Document:
        return self.model_copy(update={"blocks": (*self.blocks, block)})

    def with_block_replaced(self, block: Block) -> Document:
        return self.model_copy(
            update={"blocks": tuple(block if b.id == block.id else b for b in self.blocks)}
        )

    def with_block_inserted(self, block: Block, after_id: str | None = None) -> Document:
        if after_id is None or all(b.id != after_id for b in self.blocks):
            return self.with_block_appended(block)
        blocks: list[Block] = []
        for b in self.blocks:
            blocks.append(b)
            if b.id == after_id:
                blocks.append(block)
        return self.model_copy(update={"blocks": tuple(blocks)})

    def with_block_removed(self, block_id: str) -> Document:
        return self.model_copy(
            update={"blocks": tuple(b for b in self.blocks if b.id != block_id)}
        )

    def block(self, block_id: str) -> Block | None:
        return next((b for b in self.blocks if b.id == block_id), None)


class Stats(BaseModel):
    model_config = ConfigDict(frozen=True)

    words: int = 0
    heading_words: int = 0  # counted separately, like the reference app
    characters: int = 0
    blocks: int = 0
    reading_minutes: float = 0.0


class Theme(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    background: str
    surface: str
    text: str
    muted: str
    accent: str
    font: str = "'iA Writer Quattro', 'SF Mono', ui-monospace, monospace"
