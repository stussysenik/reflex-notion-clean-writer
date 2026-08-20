"""The single Reflex state adapter.

Thin by design: every handler dispatches an intent into `core` (statechart,
domain, services) and mirrors the resulting immutable data back into vars.
No business logic lives here — UI = f(state).
"""

from __future__ import annotations

import reflex as rx

from cleanwriter.theme import DEFAULT_THEME, THEMES
from core.domain import Block, BlockKind, Document
from core.machines import EDITOR_MACHINE, EditorEvent, EditorState, initial_state, send
from core.services import DocumentStore, compute_stats, to_markdown

_store = DocumentStore()

BLOCK_KINDS = [k.value for k in BlockKind]

_WELCOME = Document(
    title="Welcome",
    blocks=(
        Block(kind=BlockKind.H1, text="Clean Writer"),
        Block(text="A distraction-free, block-based writer. Press Enter to add a block."),
        Block(kind=BlockKind.TODO, text="Toggle typewriter mode in the top bar"),
    ),
)


class AppState(rx.State):
    doc: Document = Document()
    doc_index: list[dict[str, str]] = []
    editor_state: str = initial_state(EDITOR_MACHINE)
    theme_name: str = DEFAULT_THEME
    flash: str = ""

    # ---- derived (UI = f(state)) -------------------------------------
    @rx.var
    def blocks(self) -> list[Block]:
        return list(self.doc.blocks)

    @rx.var
    def last_block_id(self) -> str:
        return self.doc.blocks[-1].id if self.doc.blocks else ""

    @rx.var
    def is_typewriter(self) -> bool:
        return self.editor_state == EditorState.TYPEWRITER.value

    @rx.var
    def theme(self) -> dict[str, str]:
        return THEMES[self.theme_name].model_dump()

    @rx.var
    def stats_line(self) -> str:
        s = compute_stats(self.doc)
        return (
            f"{s.words} words · {s.heading_words} heading words · "
            f"{s.characters} chars · {s.reading_minutes} min read"
        )

    # ---- lifecycle -----------------------------------------------------
    @rx.event
    def on_load(self):
        self.refresh()

    @rx.event
    def refresh(self):
        """Re-read the store — picks up edits made through the MCP server."""
        docs = _store.load_all()
        if not docs:
            docs = [_store.save(_WELCOME)]
        self.doc_index = [{"id": d.id, "title": d.title} for d in docs]
        current = next((d for d in docs if d.id == self.doc.id), None)
        self.doc = current or docs[0]

    def _commit(self, doc: Document):
        self.doc = _store.save(doc)
        self.doc_index = [
            {"id": m["id"], "title": doc.title if m["id"] == doc.id else m["title"]}
            for m in self.doc_index
        ]
        self.flash = ""

    # ---- statechart ----------------------------------------------------
    @rx.event
    def toggle_typewriter(self):
        transition = send(EDITOR_MACHINE, self.editor_state, EditorEvent.TOGGLE_TYPEWRITER.value)
        self.editor_state = transition.target
        self.flash = ""

    def _guard_forward_only(self, block_id: str) -> bool:
        """True when the edit is allowed. In typewriter mode, editing any
        block but the last dispatches EDIT_PAST_BLOCK, which the statechart
        rejects."""
        if not self.is_typewriter or block_id == self.last_block_id:
            return True
        transition = send(EDITOR_MACHINE, self.editor_state, EditorEvent.EDIT_PAST_BLOCK.value)
        self.editor_state = transition.target
        if "reject_edit" in transition.actions:
            self.flash = "typewriter mode — earlier blocks are read-only"
        return False

    # ---- document intents -----------------------------------------------
    @rx.event
    def set_title(self, title: str):
        self._commit(self.doc.model_copy(update={"title": title or "Untitled"}))

    @rx.event
    def set_block_text(self, block_id: str, text: str):
        block = self.doc.block(block_id)
        if block is None or not self._guard_forward_only(block_id):
            return
        self._commit(self.doc.with_block_replaced(block.model_copy(update={"text": text})))

    @rx.event
    def set_block_kind(self, block_id: str, kind: str):
        block = self.doc.block(block_id)
        if block is None or not self._guard_forward_only(block_id):
            return
        self._commit(
            self.doc.with_block_replaced(block.model_copy(update={"kind": BlockKind(kind)}))
        )

    @rx.event
    def toggle_todo(self, block_id: str):
        block = self.doc.block(block_id)
        if block is None or not self._guard_forward_only(block_id):
            return
        self._commit(
            self.doc.with_block_replaced(block.model_copy(update={"checked": not block.checked}))
        )

    @rx.event
    def add_block(self, after_id: str = ""):
        self._commit(self.doc.with_block_inserted(Block(), after_id=after_id or None))

    @rx.event
    def block_key(self, block_id: str, key: str):
        if key == "Enter":
            self.add_block(after_id=block_id)

    @rx.event
    def delete_block(self, block_id: str):
        if not self._guard_forward_only(block_id):
            return
        self._commit(self.doc.with_block_removed(block_id))

    # ---- workspace intents ----------------------------------------------
    @rx.event
    def create_document(self):
        doc = _store.save(Document(blocks=(Block(),)))
        self.doc_index = [*self.doc_index, {"id": doc.id, "title": doc.title}]
        self.doc = doc
        self.editor_state = initial_state(EDITOR_MACHINE)

    @rx.event
    def select_document(self, doc_id: str):
        doc = _store.load(doc_id)
        if doc is not None:
            self.doc = doc
            self.editor_state = initial_state(EDITOR_MACHINE)
            self.flash = ""

    @rx.event
    def delete_document(self, doc_id: str):
        _store.delete(doc_id)
        self.refresh()

    @rx.event
    def set_theme(self, name: str):
        if name in THEMES:
            self.theme_name = name

    @rx.event
    def export_markdown(self):
        return rx.download(
            data=to_markdown(self.doc),
            filename=f"{self.doc.title.lower().replace(' ', '-') or 'untitled'}.md",
        )
