from core.domain import Block, BlockKind, Document
from core.services import DocumentStore, compute_stats, to_markdown


def _doc() -> Document:
    return Document(
        title="Essay",
        blocks=(
            Block(kind=BlockKind.H1, text="On Writing"),
            Block(text="Words matter here."),
            Block(kind=BlockKind.TODO, text="revise intro", checked=True),
            Block(kind=BlockKind.CODE, text="print('hi')"),
        ),
    )


def test_stats_counts_headings_separately():
    stats = compute_stats(_doc())
    assert stats.heading_words == 2
    assert stats.words == 3 + 2 + 1  # body + todo + code words
    assert stats.blocks == 4
    assert stats.reading_minutes == round(8 / 200, 1)


def test_markdown_export():
    md = to_markdown(_doc())
    assert md.startswith("# Essay\n")
    assert "# On Writing" in md
    assert "- [x] revise intro" in md
    assert "```\nprint('hi')\n```" in md
    assert md.endswith("\n")


def test_store_round_trip(tmp_path):
    store = DocumentStore(tmp_path / "docs.json")
    doc = _doc()

    store.save(doc)
    assert store.load(doc.id) == doc

    updated = doc.model_copy(update={"title": "Essay v2"})
    store.save(updated)
    assert len(store.load_all()) == 1
    assert store.load(doc.id).title == "Essay v2"

    store.delete(doc.id)
    assert store.load_all() == []


def test_store_load_missing_file_is_empty(tmp_path):
    assert DocumentStore(tmp_path / "nope.json").load_all() == []
