"""The editor statechart.

Two top-level modes govern how the document may be edited:

- drafting:   any block is editable.
- typewriter: forward-only writing — only the last block accepts edits;
              attempts to edit earlier blocks are rejected (action
              "reject_edit"), never silently applied.
"""

from __future__ import annotations

from enum import Enum


class EditorState(str, Enum):
    DRAFTING = "drafting"
    TYPEWRITER = "typewriter"


class EditorEvent(str, Enum):
    TOGGLE_TYPEWRITER = "TOGGLE_TYPEWRITER"
    EDIT_PAST_BLOCK = "EDIT_PAST_BLOCK"


EDITOR_MACHINE: dict = {
    "id": "editor",
    "initial": EditorState.DRAFTING.value,
    "states": {
        EditorState.DRAFTING.value: {
            "on": {
                EditorEvent.TOGGLE_TYPEWRITER.value: EditorState.TYPEWRITER.value,
            }
        },
        EditorState.TYPEWRITER.value: {
            "on": {
                EditorEvent.TOGGLE_TYPEWRITER.value: EditorState.DRAFTING.value,
                EditorEvent.EDIT_PAST_BLOCK.value: {
                    "target": EditorState.TYPEWRITER.value,
                    "actions": ["reject_edit"],
                },
            }
        },
    },
}
