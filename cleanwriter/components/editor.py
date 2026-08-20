"""Block editor. Dumb component: renders blocks, dispatches intents."""

from __future__ import annotations

import reflex as rx

from cleanwriter.state import BLOCK_KINDS, AppState
from core.domain import Block

_EDITOR_FONT = "'iA Writer Quattro', ui-monospace, 'SF Mono', Menlo, monospace"

_RESET = {
    "background": "transparent",
    "border": "none",
    "outline": "none",
    "width": "100%",
    "font_family": _EDITOR_FONT,
    "color": AppState.theme["text"],
}


def _kind_select(block: Block) -> rx.Component:
    return rx.el.select(
        *[rx.el.option(k, value=k) for k in BLOCK_KINDS],
        name=f"kind-{block.id}",
        value=block.kind.to(str),
        on_change=lambda kind: AppState.set_block_kind(block.id, kind),
        style={
            "background": "transparent",
            "border": "none",
            "color": AppState.theme["muted"],
            "font_size": "0.7rem",
            "width": "3.4rem",
            "cursor": "pointer",
            "flex_shrink": "0",
        },
    )


def _text_input(block: Block, locked: rx.Var) -> rx.Component:
    kind = block.kind.to(str)
    field = rx.el.input(
        name=f"text-{block.id}",
        value=block.text,
        placeholder=rx.cond(kind == "todo", "To-do…", "Write…"),
        on_change=lambda text: AppState.set_block_text(block.id, text),
        on_key_down=lambda key, info: AppState.block_key(block.id, key),
        read_only=locked,
        style={
            **_RESET,
            "font_size": rx.match(
                kind, ("h1", "1.9rem"), ("h2", "1.45rem"), ("h3", "1.15rem"), "1.05rem"
            ),
            "font_weight": rx.match(kind, ("h1", "700"), ("h2", "650"), ("h3", "600"), "400"),
            "text_decoration": rx.cond(
                (kind == "todo") & block.checked, "line-through", "none"
            ),
            "opacity": rx.cond(locked | ((kind == "todo") & block.checked), "0.55", "1"),
        },
    )
    return rx.debounce_input(field, debounce_timeout=250)


def _code_input(block: Block, locked: rx.Var) -> rx.Component:
    return rx.el.textarea(
        name=f"code-{block.id}",
        default_value=block.text,
        placeholder="code…",
        on_blur=lambda text: AppState.set_block_text(block.id, text),
        read_only=locked,
        rows=4,
        style={
            **_RESET,
            "font_size": "0.9rem",
            "background": AppState.theme["surface"],
            "border_radius": "6px",
            "padding": "13px",
            "resize": "vertical",
        },
    )


def _block_row(block: Block) -> rx.Component:
    kind = block.kind.to(str)
    locked = AppState.is_typewriter & (block.id != AppState.last_block_id)
    return rx.el.div(
        _kind_select(block),
        rx.cond(
            kind == "todo",
            rx.el.input(
                type="checkbox",
                name=f"todo-{block.id}",
                checked=block.checked,
                on_change=lambda _checked: AppState.toggle_todo(block.id),
                style={"accent_color": AppState.theme["accent"], "flex_shrink": "0"},
            ),
        ),
        rx.cond(kind == "code", _code_input(block, locked), _text_input(block, locked)),
        rx.el.button(
            "×",
            on_click=lambda: AppState.delete_block(block.id),
            title="Delete block",
            style={
                "background": "transparent",
                "border": "none",
                "color": AppState.theme["muted"],
                "cursor": "pointer",
                "font_size": "1rem",
                "flex_shrink": "0",
            },
        ),
        style={
            "display": "flex",
            "align_items": "center",
            "gap": "8px",
            "padding": "2px 0",
            "border_left": rx.cond(
                locked,
                f"2px solid {AppState.theme['muted']}",
                "2px solid transparent",
            ),
            "padding_left": "8px",
        },
    )


def editor() -> rx.Component:
    return rx.el.main(
        rx.foreach(AppState.blocks, _block_row),
        rx.el.button(
            "+ block",
            on_click=AppState.add_block(""),
            style={
                "background": "transparent",
                "border": "none",
                "color": AppState.theme["muted"],
                "cursor": "pointer",
                "font_size": "0.85rem",
                "padding": "13px 0 0 8px",
                "text_align": "left",
            },
        ),
        style={
            "max_width": "68ch",
            "width": "100%",
            "margin": "0 auto",
            "padding": "34px 21px 89px",
            "flex": "1",
            "overflow_y": "auto",
        },
    )
