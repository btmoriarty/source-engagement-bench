import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for sub in ("validation", "known_states", "lib"):
    path = str(REPO / sub)
    if path not in sys.path:
        sys.path.insert(0, path)
