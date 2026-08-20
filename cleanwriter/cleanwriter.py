"""App entry: composes the Notion-style shell and wires PWA metadata."""

import reflex as rx

from cleanwriter.components import editor, sidebar, statusbar, topbar
from cleanwriter.state import AppState


def index() -> rx.Component:
    return rx.el.div(
        sidebar(),
        rx.el.div(
            topbar(),
            editor(),
            statusbar(),
            style={
                "display": "flex",
                "flex_direction": "column",
                "flex": "1",
                "height": "100dvh",
                "min_width": "0",
            },
        ),
        style={
            "display": "flex",
            "background": AppState.theme["background"],
            "color": AppState.theme["text"],
            "font_family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
            "transition": "background 0.2s ease, color 0.2s ease",
        },
    )


app = rx.App(
    head_components=[
        rx.el.link(rel="manifest", href="/manifest.json"),
        rx.el.meta(name="theme-color", content="#12141C"),
        rx.el.link(rel="apple-touch-icon", href="/icon-192.png"),
        rx.script(
            "if ('serviceWorker' in navigator) {"
            " window.addEventListener('load', () =>"
            " navigator.serviceWorker.register('/sw.js')); }"
        ),
    ],
)
app.add_page(index, route="/", title="Clean Writer", on_load=AppState.on_load)
