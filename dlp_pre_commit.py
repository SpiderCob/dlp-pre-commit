import argparse
import sys
from pathlib import Path

from dlp_patterns import scan


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--fail-on", choices=("HIGH", "CRITICAL"), required=True)
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args(argv)

    found = False
    read_error = False
    for path in args.files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"{str(path)!r}: could not read file: {exc.strerror}", file=sys.stderr)
            read_error = True
            continue

        result = scan(text, secrets_only=True)
        findings = result.critical + result.high if args.fail_on == "HIGH" else result.critical
        for finding in findings:
            print(f"{str(path)!r}: {finding.severity} {finding.description} ({finding.position})")
            found = True

    return 2 if read_error else int(found)
