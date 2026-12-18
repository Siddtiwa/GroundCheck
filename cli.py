"""Command-line entry point for GroundCheck."""

import argparse
import json
from pathlib import Path
import sys

from checker import check


def main():
    parser = argparse.ArgumentParser(description="Check answer claims against a reference.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("answer", type=Path)
    parser.add_argument("--strict", action="store_true",
                        help="exit 1 if any claim is not SUPPORTED")
    args = parser.parse_args()
    try:
        reference = args.reference.read_text(encoding="utf-8")
        answer = args.answer.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print("Unable to read input: " + " ".join(str(error).splitlines()), file=sys.stderr)
        return 2
    results = check(reference, answer)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return int(args.strict and any(r["verdict"] != "SUPPORTED" for r in results))


if __name__ == "__main__":
    sys.exit(main())
