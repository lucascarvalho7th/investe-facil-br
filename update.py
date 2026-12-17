#!/usr/bin/env python3
"""Download official data and generate the JSON files used by the site.

    python update.py                 # everything (first run downloads ~1 GB, then uses the cache)
    python update.py --only banks    # just refresh bank rates
    python update.py --skip funds    # everything except the CVM fund ranking
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "pipeline"))

from investe_data.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
