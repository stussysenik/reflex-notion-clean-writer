"""JSON-file document persistence.

One JSON file holds all documents. Both the Reflex UI and the MCP server
read/write through this store, which is what makes the app "headless": an
agent editing via MCP and a human editing via the UI share one source of
truth. Writes are atomic (tmp file + rename).
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from core.domain import Document

DEFAULT_PATH = Path(
    os.environ.get("CLEAN_WRITER_DB", Path.home() / ".clean-writer" / "documents.json")
)


class DocumentStore:
    def __init__(self, path: Path | str = DEFAULT_PATH):
        self.path = Path(path)

    def load_all(self) -> list[Document]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text())
        return [Document.model_validate(d) for d in raw["documents"]]

    def load(self, doc_id: str) -> Document | None:
        return next((d for d in self.load_all() if d.id == doc_id), None)

    def save(self, doc: Document) -> Document:
        docs = self.load_all()
        by_id = {d.id: d for d in docs}
        by_id[doc.id] = doc
        self._write(list(by_id.values()))
        return doc

    def delete(self, doc_id: str) -> None:
        self._write([d for d in self.load_all() if d.id != doc_id])

    def _write(self, docs: list[Document]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            {"documents": [d.model_dump(mode="json") for d in docs]}, indent=2
        )
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w") as f:
                f.write(payload)
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
