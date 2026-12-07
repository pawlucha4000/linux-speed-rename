# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Paul Bittner
import configparser
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

from linux_speed_rename import integrations as I  # noqa: E402

EXISTING = """<?xml version="1.0" encoding="UTF-8"?>
<actions>
<action>
	<icon>utilities-terminal</icon>
	<name>Open Terminal Here</name>
	<unique-id>1234-1</unique-id>
	<command>exo-open --working-directory %f --launch TerminalEmulator</command>
	<patterns>*</patterns>
	<directories/>
</action>
</actions>
"""


class ThunarTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "Thunar", "uca.xml")
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(EXISTING)

    def tearDown(self):
        self.tmp.cleanup()

    def actions(self):
        return ET.parse(self.path).getroot().findall("action")

    def test_add_keeps_existing_and_is_idempotent(self):
        I.add_thunar_action("/usr/bin/linux-speed-rename", self.path)
        I.add_thunar_action("/usr/bin/linux-speed-rename", self.path)
        acts = self.actions()
        self.assertEqual([a.findtext("name") for a in acts], ["Open Terminal Here", "Linux Speed Rename …"])
        self.assertEqual(acts[1].findtext("command"), "/usr/bin/linux-speed-rename %F")
        self.assertIsNotNone(acts[1].find("other-files"))
        self.assertTrue(os.path.isfile(self.path + ".bak"))

    def test_remove_only_our_action(self):
        I.add_thunar_action("linux-speed-rename", self.path)
        self.assertTrue(I.remove_thunar_action(self.path))
        self.assertEqual([a.findtext("name") for a in self.actions()], ["Open Terminal Here"])
        self.assertFalse(I.remove_thunar_action(self.path))

    def test_new_file_without_system_defaults(self):
        path = os.path.join(self.tmp.name, "neu", "Thunar", "uca.xml")
        old = I.SYSTEM_UCA
        I.SYSTEM_UCA = os.path.join(self.tmp.name, "fehlt.xml")
        try:
            I.add_thunar_action("linux-speed-rename", path)
        finally:
            I.SYSTEM_UCA = old
        self.assertEqual(len(ET.parse(path).getroot().findall("action")), 1)


class IntegrationFilesTest(unittest.TestCase):
    def test_desktop_style_files_parse(self):
        for rel in ("integrations/dolphin/linux-speed-rename.desktop",
                    "integrations/file-manager-actions/linux-speed-rename.desktop"):
            with self.subTest(file=rel):
                cp = configparser.RawConfigParser(strict=True)
                cp.optionxform = str
                cp.read(os.path.join(ROOT, rel), encoding="utf-8")
                execs = [cp[s]["Exec"] for s in cp.sections() if "Exec" in cp[s]]
                self.assertEqual(execs, ["@LAUNCHER@ %F"])

    def test_python_extension_template_compiles(self):
        with open(os.path.join(ROOT, "integrations/python-extension.py.in"), encoding="utf-8") as f:
            src = f.read()
        for fm, versions in (("Nautilus", '("4.0", "3.0")'), ("Caja", '("2.0",)')):
            with self.subTest(fm=fm):
                code = (src.replace("@FM@", fm).replace("@VERSIONS@", versions)
                        .replace("@PYPKG@", "x").replace("@LAUNCHER@", "/usr/bin/linux-speed-rename"))
                self.assertNotIn("@", code.replace("@users", ""))
                compile(code, fm, "exec")


if __name__ == "__main__":
    unittest.main()
