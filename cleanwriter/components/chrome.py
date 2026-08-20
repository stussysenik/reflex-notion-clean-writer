"""Top bar (title, mode toggle, export) and status bar (stats, flash)."""

from __future__ import annotations

import reflex as rx

from cleanwriter.state import AppState

_BUTTON = {
    "background": "transparent",
    "border": f"1px solid {AppState.theme['muted']}55",
    "border_radius": "5px",
    "color": AppState.theme["muted"],
    "cursor": "pointer",
    "font_size": "0.8rem",
    "padding": "3px 10px",
}


def topbar() -> rx.Component:
    title = rx.el.input(
        name="doc-title",
        value=AppState.doc.title,
        on_change=AppState.set_title,
        placeholder="Untitled",
        style={
            "background": "transparent",
            "border": "none",
            "outline": "none",
            "font_size": "1rem",
            "font_weight": "600",
            "color": AppState.theme["text"],
            "flex": "1",
        },
    )
    return rx.el.header(
        rx.debounce_input(title, debounce_timeout=250),
        rx.el.button(
            rx.cond(AppState.is_typewriter, "⌨ typewriter on", "⌨ typewriter off"),
            on_click=AppState.toggle_typewriter,
            style={
                **_BUTTON,
                "color": rx.cond(
                    AppState.is_typewriter, AppState.theme["accent"], AppState.theme["muted"]
                ),
                "border_color": rx.cond(
                    AppState.is_typewriter,
                    AppState.theme["accent"],
                    f"{AppState.theme['muted']}55",
                ),
            },
        ),
        rx.el.button("↓ .md", on_click=AppState.export_markdown, style=_BUTTON),
        style={
            "display": "flex",
            "align_items": "center",
            "gap": "13px",
            "padding": "13px 21px",
            "border_bottom": f"1px solid {AppState.theme['muted']}22",
        },
    )


def statusbar() -> rx.Component:
    return rx.el.footer(
        rx.el.span(AppState.stats_line),
        rx.cond(
            AppState.flash != "",
            rx.el.span(AppState.flash, style={"color": AppState.theme["accent"]}),
        ),
        style={
            "display": "flex",
            "justify_content": "space-between",
            "gap": "13px",
            "padding": "8px 21px",
            "font_size": "0.75rem",
            "color": AppState.theme["muted"],
            "border_top": f"1px solid {AppState.theme['muted']}22",
        },
    )
