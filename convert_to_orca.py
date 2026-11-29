#!/usr/bin/env python3
"""Export Castor Georgia Tech as a content-only Orca plugin."""

import json
from pathlib import Path

from convert_to_terminal import extract_terminal_colors

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "themes" / "castor-georgia-tech-dark.json"
OUTPUT = ROOT / "orca-themes" / "castor-georgia-tech" / "themes"

APP_COLORS = {
    "--background": "editor.background",
    "--editor-surface": "editor.background",
    "--foreground": "editor.foreground",
    "--card": "sideBarSectionHeader.background",
    "--popover": "editorWidget.background",
    "--primary": "button.background",
    "--primary-foreground": "button.foreground",
    "--secondary": "button.secondaryBackground",
    "--muted": "input.background",
    "--muted-foreground": "tab.inactiveForeground",
    "--accent": "list.activeSelectionBackground",
    "--accent-foreground": "list.activeSelectionForeground",
    "--border": "sideBar.border",
    "--input": "input.border",
    "--ring": "button.background",
    "--sidebar": "sideBar.background",
    "--sidebar-foreground": "sideBar.foreground",
    "--worktree-sidebar": "activityBar.background",
    "--worktree-sidebar-active": "list.activeSelectionBackground",
    "--worktree-sidebar-active-border": "input.border",
    "--tab-bar": "editorGroupHeader.tabsBackground",
    "--tab-active": "tab.activeBackground",
    "--tab-active-foreground": "tab.activeForeground",
    "--tab-active-indicator": "tab.activeBorderTop",
    "--tab-inactive-foreground": "tab.inactiveForeground",
    "--split-divider": "panel.border",
    "--split-divider-hover": "button.background",
    "--text-link": "terminal.ansiBrightBlue",
    "--editor-selection": "editor.selectionBackground",
    "--chat-user-message": "list.inactiveSelectionBackground",
    "--chat-bold-foreground": "tab.activeForeground",
    "--chat-inline-code": "input.background",
    "--chat-code-block": "input.background",
    "--git-decoration-added": "editorGutter.addedBackground",
    "--git-decoration-modified": "gitDecoration.modifiedResourceForeground",
    "--git-decoration-deleted": "gitDecoration.deletedResourceForeground",
    "--git-decoration-renamed": "terminal.ansiBrightBlue",
    "--git-decoration-untracked": "gitDecoration.untrackedResourceForeground",
    "--git-decoration-ignored": "gitDecoration.ignoredResourceForeground",
}


def app_theme(source: dict) -> dict:
    colors = source["colors"]
    token_colors = []
    for rule in source["tokenColors"]:
        scopes = rule["scope"]
        if isinstance(scopes, str):
            scopes = [scopes]
        # Orca does not interpret TextMate descendant selectors.
        scopes = [scope for scope in scopes if len(scope.split()) == 1]
        if scopes:
            token_colors.append({"scope": scopes, "settings": rule["settings"]})

    return {
        "schemaVersion": 1,
        "base": source["type"],
        "tokens": {token: colors[key] for token, key in APP_COLORS.items()},
        "tokenColors": token_colors,
    }


def terminal_theme(source: dict) -> dict:
    colors = extract_terminal_colors(source)
    if colors is None:
        raise ValueError(f"{SOURCE.name} is missing terminal colors")

    return {
        "schemaVersion": 1,
        "mode": source["type"],
        "terminal": {
            "background": colors["background"],
            "foreground": colors["foreground"],
            "cursor": colors["cursor"],
            "cursorAccent": colors["background"],
            "selectionBackground": colors["selection"],
            **colors["normal"],
            **{
                f"bright{name.title()}": color
                for name, color in colors["bright"].items()
            },
        },
    }


def main() -> None:
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for filename, theme in (
        ("dark.json", app_theme(source)),
        ("terminal.json", terminal_theme(source)),
    ):
        (OUTPUT / filename).write_text(
            json.dumps(theme, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
