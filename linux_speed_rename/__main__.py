# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Paul Bittner
import os
import shutil
import sys

from .integrations import run_cli


def _launcher() -> str:
    found = shutil.which("linux-speed-rename")
    if found:
        return found
    local = os.path.expanduser("~/.local/bin/linux-speed-rename")
    return local if os.path.isfile(local) else "linux-speed-rename"


code = run_cli(sys.argv[1:], _launcher())
if code is not None:
    sys.exit(code)

from .app import main  # noqa: E402

sys.exit(main())
