import pytest

from core.machines import EDITOR_MACHINE, EditorEvent, EditorState, initial_state, send


def test_initial_state_is_drafting():
    assert initial_state(EDITOR_MACHINE) == EditorState.DRAFTING.value


def test_toggle_round_trips():
    s = initial_state(EDITOR_MACHINE)
    t1 = send(EDITOR_MACHINE, s, EditorEvent.TOGGLE_TYPEWRITER.value)
    assert t1.target == EditorState.TYPEWRITER.value and t1.changed
    t2 = send(EDITOR_MACHINE, t1.target, EditorEvent.TOGGLE_TYPEWRITER.value)
    assert t2.target == EditorState.DRAFTING.value


def test_typewriter_rejects_editing_past_blocks():
    t = send(EDITOR_MACHINE, EditorState.TYPEWRITER.value, EditorEvent.EDIT_PAST_BLOCK.value)
    assert t.target == EditorState.TYPEWRITER.value
    assert "reject_edit" in t.actions


def test_unknown_event_is_ignored_not_error():
    t = send(EDITOR_MACHINE, EditorState.DRAFTING.value, "NONSENSE")
    assert t.target == EditorState.DRAFTING.value
    assert not t.changed and t.actions == ()


def test_unknown_state_raises():
    with pytest.raises(ValueError):
        send(EDITOR_MACHINE, "limbo", EditorEvent.TOGGLE_TYPEWRITER.value)
