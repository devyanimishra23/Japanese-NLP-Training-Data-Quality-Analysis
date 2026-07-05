"""Download the WRIME v2 dataset from its official GitHub repository."""

import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from jaqa import config  # noqa: E402


def main() -> None:
    if config.WRIME_PATH.exists():
        print(f"Already present: {config.WRIME_PATH}")
        return
    print(f"Downloading WRIME v2 from {config.WRIME_URL} ...")
    urllib.request.urlretrieve(config.WRIME_URL, config.WRIME_PATH)
    size_mb = config.WRIME_PATH.stat().st_size / 1e6
    print(f"Saved {config.WRIME_PATH} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
