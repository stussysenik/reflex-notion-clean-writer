import pytest
from pydantic import ValidationError

from core.domain import Block, BlockKind, Document


def test_blocks_are_immutable():
    block = Block(text="hello")
    with pytest.raises(ValidationError):
        block.text = "mutated"


def test_document_block_operations_return_new_copies():
    doc = Document(title="Draft")
    block = Block(text="first")

    appended = doc.with_block_appended(block)
    assert doc.blocks == ()
    assert [b.text for b in appended.blocks] == ["first"]

    edited = appended.with_block_replaced(block.model_copy(update={"text": "edited"}))
    assert appended.block(block.id).text == "first"
    assert edited.block(block.id).text == "edited"

    removed = edited.with_block_removed(block.id)
    assert removed.blocks == ()
    assert edited.block(block.id) is not None


def test_insert_after_places_block_mid_document():
    first, last = Block(text="a"), Block(text="c")
    doc = Document(blocks=(first, last))
    mid = Block(text="b")
    assert [b.text for b in doc.with_block_inserted(mid, after_id=first.id).blocks] == ["a", "b", "c"]
    assert [b.text for b in doc.with_block_inserted(mid, after_id="ghost").blocks] == ["a", "c", "b"]


def test_todo_block_defaults():
    todo = Block(kind=BlockKind.TODO, text="ship it")
    assert todo.checked is False
