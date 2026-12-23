import argparse
import codecs
import re
import sys
from pathlib import Path

from dlp_patterns import scan


PRIVATE_KEY_HEADER = re.compile(
    r"-----BEGIN (?:(?:RSA |EC |OPENSSH |ED25519 )?PRIVATE KEY|PGP PRIVATE KEY BLOCK)-----"
)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--fail-on", choices=("HIGH", "CRITICAL"), required=True)
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args(argv)

    found = False
    read_error = False
    for path in args.files:
        try:
            data = path.read_bytes()
        except OSError as exc:
            print(f"{str(path)!r}: could not read file: {exc.strerror}", file=sys.stderr)
            read_error = True
            continue

        encoding = "utf-16" if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)) else "utf-8"
        text = data.decode(encoding, errors="replace")
        result = scan(text, secrets_only=True)
        findings = result.critical + result.high if args.fail_on == "HIGH" else result.critical
        for finding in findings:
            print(f"{str(path)!r}: {finding.severity} {finding.description} ({finding.position})")
            found = True

        for match in PRIVATE_KEY_HEADER.finditer(text):
            print(f"{str(path)!r}: CRITICAL Private Key (char {match.start()}-{match.end()})")
            found = True

    return 2 if read_error else int(found)
