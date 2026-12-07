# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Paul Bittner
"""Per-user file-manager integrations that cannot be installed system-wide.

Thunar keeps its right-click "custom actions" in ~/.config/Thunar/uca.xml.
    linux-speed-rename --add-thunar-action
    linux-speed-rename --remove-thunar-action
"""

from __future__ import annotations

import os
import shutil
import xml.etree.ElementTree as ET

UNIQUE_ID = "linux-speed-rename"
SYSTEM_UCA = "/etc/xdg/Thunar/uca.xml"


def thunar_uca_path() -> str:
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "Thunar", "uca.xml")


def _load(path: str) -> ET.ElementTree:
    if os.path.isfile(path):
        return ET.parse(path)
    # Without a user file Thunar shows the system defaults; start from them so they stay.
    if os.path.isfile(SYSTEM_UCA):
        return ET.parse(SYSTEM_UCA)
    return ET.ElementTree(ET.Element("actions"))


def _write(tree: ET.ElementTree, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and not os.path.isfile(path + ".bak"):
        shutil.copy2(path, path + ".bak")
    ET.indent(tree, space="\t")
    tmp = path + ".tmp"
    tree.write(tmp, encoding="UTF-8", xml_declaration=True)
    os.replace(tmp, path)


def _find(root: ET.Element):
    return [a for a in root.findall("action") if (a.findtext("unique-id") or "") == UNIQUE_ID]


def add_thunar_action(launcher: str = "linux-speed-rename", path: str | None = None) -> bool:
    """Adds (or updates) the custom action. Returns True if the file changed."""
    path = path or thunar_uca_path()
    tree = _load(path)
    root = tree.getroot()
    for old in _find(root):
        root.remove(old)
    action = ET.SubElement(root, "action")
    for tag, text in (("icon", "edit-find-replace"), ("name", "Linux Speed Rename …"), ("submenu", ""),
                      ("unique-id", UNIQUE_ID), ("command", f"{launcher} %F"),
                      ("description", "Rename the selected files"), ("range", ""), ("patterns", "*")):
        ET.SubElement(action, tag).text = text
    for tag in ("directories", "audio-files", "image-files", "other-files", "text-files", "video-files"):
        ET.SubElement(action, tag)
    _write(tree, path)
    return True


def remove_thunar_action(path: str | None = None) -> bool:
    """Removes the custom action again. Returns True if something was removed."""
    path = path or thunar_uca_path()
    if not os.path.isfile(path):
        return False
    tree = ET.parse(path)
    root = tree.getroot()
    found = _find(root)
    for old in found:
        root.remove(old)
    if found:
        _write(tree, path)
    return bool(found)


def run_cli(args: list[str], launcher: str) -> int | None:
    """Handles the integration options; returns an exit code, or None if none was given."""
    if "--add-thunar-action" in args:
        add_thunar_action(launcher)
        print(f"Thunar: right-click entry added to {thunar_uca_path()} – restart Thunar (thunar -q).")
        return 0
    if "--remove-thunar-action" in args:
        removed = remove_thunar_action()
        print("Thunar: right-click entry removed." if removed else "Thunar: no entry found.")
        return 0
    return None
