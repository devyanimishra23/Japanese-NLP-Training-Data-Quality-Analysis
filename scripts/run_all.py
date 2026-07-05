"""Run the full JAQA pipeline end to end."""

import runpy
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGES = [
    "download_data.py",
    "01_run_eda.py",
    "02_run_linguistic_analysis.py",
    "03_run_agreement.py",
    "04_run_quality_checks.py",
    "05_run_error_analysis.py",
]


def main() -> None:
    t0 = time.time()
    for stage in STAGES:
        print(f"\n{'=' * 70}\nRunning {stage}\n{'=' * 70}")
        runpy.run_path(str(HERE / stage), run_name="__main__")
    print(f"\nPipeline complete in {time.time() - t0:.0f}s. "
          f"See results/, figures/, docs/report.md")


if __name__ == "__main__":
    sys.exit(main())
