"""Notion-style workspace sidebar: document list, new doc, themes."""

from __future__ import annotations

import reflex as rx

from cleanwriter.state import AppState
from cleanwriter.theme import THEMES

_GHOST_BUTTON = {
    "background": "transparent",
    "border": "none",
    "cursor": "pointer",
    "color": AppState.theme["muted"],
}


def _doc_row(meta: dict[str, str]) -> rx.Component:
    active = meta["id"] == AppState.doc.id
    return rx.el.div(
        rx.el.span(
            meta["title"],
            style={
                "overflow": "hidden",
                "text_overflow": "ellipsis",
                "white_space": "nowrap",
            },
        ),
        rx.el.button(
            "×",
            on_click=AppState.delete_document(meta["id"]).stop_propagation,
            title="Delete document",
            style=_GHOST_BUTTON,
        ),
        on_click=AppState.select_document(meta["id"]),
        style={
            "display": "flex",
            "justify_content": "space-between",
            "align_items": "center",
            "gap": "8px",
            "padding": "5px 8px",
            "border_radius": "5px",
            "cursor": "pointer",
            "font_size": "0.9rem",
            "color": rx.cond(active, AppState.theme["text"], AppState.theme["muted"]),
            "background": rx.cond(active, AppState.theme["background"], "transparent"),
        },
    )


def _theme_swatch(name: str) -> rx.Component:
    theme = THEMES[name]
    return rx.el.button(
        on_click=AppState.set_theme(name),
        title=name,
        style={
            "width": "21px",
            "height": "21px",
            "border_radius": "50%",
            "cursor": "pointer",
            "background": theme.background,
            "border": rx.cond(
                AppState.theme_name == name,
                f"2px solid {theme.accent}",
                f"1px solid {theme.muted}",
            ),
        },
    )


def sidebar() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.span("clean writer", style={"font_weight": "600", "font_size": "0.9rem"}),
            rx.el.button("↻", on_click=AppState.refresh, title="Reload from disk", style=_GHOST_BUTTON),
            style={"display": "flex", "justify_content": "space-between", "align_items": "center"},
        ),
        rx.el.button(
            "+ new document",
            on_click=AppState.create_document,
            style={**_GHOST_BUTTON, "text_align": "left", "font_size": "0.85rem", "padding": "5px 8px"},
        ),
        rx.el.nav(
            rx.foreach(AppState.doc_index, _doc_row),
            style={"display": "flex", "flex_direction": "column", "gap": "2px", "flex": "1", "overflow_y": "auto"},
        ),
        rx.el.div(
            *[_theme_swatch(name) for name in THEMES],
            style={"display": "flex", "gap": "8px", "padding_top": "13px"},
        ),
        style={
            "width": "248px",
            "flex_shrink": "0",
            "display": "flex",
            "flex_direction": "column",
            "gap": "13px",
            "padding": "21px 13px",
            "background": AppState.theme["surface"],
            "border_right": f"1px solid {AppState.theme['muted']}22",
            "height": "100dvh",
        },
    )
