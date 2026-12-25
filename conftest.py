"""The scripts of the steps run inside containers and import each other by name, so tests do the same."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for folder in (ROOT / "tests", ROOT / "modules" / "scripts", *sorted(ROOT.glob("pipelines/*/scripts"))):
    sys.path.insert(0, str(folder))
