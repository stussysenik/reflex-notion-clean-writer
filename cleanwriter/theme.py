"""Theme presets as pure data (core.domain.Theme). Add a preset, get a theme."""

from core.domain import Theme

DEFAULT_THEME = "classic"

THEMES: dict[str, Theme] = {
    "classic": Theme(
        name="classic",
        background="#FCFCFA",
        surface="#F2F1EC",
        text="#21201C",
        muted="#87857E",
        accent="#205EA6",
    ),
    "paper": Theme(
        name="paper",
        background="#F7F1E3",
        surface="#EFE6D2",
        text="#4A4238",
        muted="#9C8F7C",
        accent="#8B6F47",
    ),
    "midnight": Theme(
        name="midnight",
        background="#12141C",
        surface="#1A1D28",
        text="#D5D9E4",
        muted="#6B7186",
        accent="#7AA2F7",
    ),
    "terminal": Theme(
        name="terminal",
        background="#0C0F0C",
        surface="#141A14",
        text="#A8D8A8",
        muted="#4F6B4F",
        accent="#4AF626",
    ),
}
