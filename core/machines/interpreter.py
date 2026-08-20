"""Minimal xstate-semantics statechart interpreter.

A machine is plain data (dict), mirroring xstate's JSON config shape:

    {
        "id": "editor",
        "initial": "drafting",
        "states": {
            "drafting": {"on": {"TOGGLE_TYPEWRITER": "typewriter"}},
            "typewriter": {
                "on": {
                    "TOGGLE_TYPEWRITER": "drafting",
                    "EDIT_PAST_BLOCK": {"target": "typewriter", "actions": ["reject_edit"]},
                }
            },
        },
    }

`send` is a pure function: (machine, state, event) -> Transition. Unknown
events are ignored (xstate semantics: no matching transition, no change).
Impossible states are unrepresentable — you can only be in a declared state.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class Transition(BaseModel):
    model_config = ConfigDict(frozen=True)

    target: str
    actions: tuple[str, ...] = ()
    changed: bool = True


def initial_state(machine: dict) -> str:
    return machine["initial"]


def send(machine: dict, state: str, event: str) -> Transition:
    node = machine["states"].get(state)
    if node is None:
        raise ValueError(f"unknown state {state!r} for machine {machine['id']!r}")
    spec = node.get("on", {}).get(event)
    if spec is None:
        return Transition(target=state, changed=False)
    if isinstance(spec, str):
        return Transition(target=_check(machine, spec))
    return Transition(
        target=_check(machine, spec.get("target", state)),
        actions=tuple(spec.get("actions", ())),
    )


def _check(machine: dict, target: str) -> str:
    if target not in machine["states"]:
        raise ValueError(f"transition targets undeclared state {target!r}")
    return target
