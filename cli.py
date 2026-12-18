"""Command-line entry point for GroundCheck."""

import argparse
import json
from pathlib import Path

from checker import check


def main():
    parser = argparse.ArgumentParser(description="Check answer claims against a reference.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("answer", type=Path)
    args = parser.parse_args()
    results = check(args.reference.read_text(encoding="utf-8"),
                    args.answer.read_text(encoding="utf-8"))
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
