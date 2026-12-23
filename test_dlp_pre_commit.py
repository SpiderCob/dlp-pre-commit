import codecs
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from dlp_pre_commit import main


class OfflineScanTests(unittest.TestCase):
    def test_clean_files_and_empty_input(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()) as output:
            path = Path(tmp, "clean.txt")
            path.write_text("Contact ada@example.invalid for office hours.", encoding="utf-8")
            self.assertEqual(main(["--fail-on=HIGH", "--", str(path)]), 0)
            self.assertEqual(main(["--fail-on=HIGH", "--"]), 0)
        self.assertEqual(output.getvalue(), "")

    def test_thresholds_and_secret_values(self):
        with TemporaryDirectory() as tmp:
            high = Path(tmp, "high.txt")
            critical = Path(tmp, "critical.txt")
            high.write_text('password = "DemoPass!"', encoding="utf-8")
            critical.write_text(
                "postgresql://" + "fixture:NoRealUser7!@db.example.invalid:5432/example",
                encoding="utf-8",
            )

            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--fail-on=CRITICAL", "--", str(high)]), 0)
            self.assertEqual(output.getvalue(), "")

            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--fail-on=HIGH", "--", str(high), str(critical)]), 1)
                self.assertEqual(main(["--fail-on=CRITICAL", "--", str(critical)]), 1)
            self.assertIn("HIGH Hardcoded Password", output.getvalue())
            self.assertIn("CRITICAL Database Connection String", output.getvalue())
            self.assertNotIn("DemoPass!", output.getvalue())
            self.assertNotIn("NoRealUser7!", output.getvalue())

    def test_unreadable_path_is_an_error_not_an_option(self):
        with redirect_stderr(io.StringIO()) as output, TemporaryDirectory() as tmp:
            missing = str(Path(tmp, "missing"))
            self.assertEqual(main(["--fail-on=HIGH", "--", "--fail-on=CRITICAL", missing]), 2)
        self.assertIn("'--fail-on=CRITICAL': could not read file", output.getvalue())
        self.assertIn(repr(missing), output.getvalue())

    def test_private_keys_block_at_both_thresholds(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp, "key.txt")
            headers = [f"{kind} PRIVATE KEY" for kind in ("RSA", "EC", "OPENSSH", "ED25519")]
            headers.extend(("PRIVATE KEY", "PGP PRIVATE KEY BLOCK"))
            for header in headers:
                path.write_text(f"-----BEGIN {header}-----\nfixture-body\n", encoding="utf-8")
                for threshold in ("HIGH", "CRITICAL"):
                    with self.subTest(header=header, threshold=threshold), redirect_stdout(io.StringIO()) as output:
                        self.assertEqual(main([f"--fail-on={threshold}", "--", str(path)]), 1)
                        self.assertIn("CRITICAL Private Key", output.getvalue())
                        self.assertNotIn("fixture-body", output.getvalue())

            path.write_text("-----BEGIN PUBLIC KEY-----\n", encoding="utf-8")
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--fail-on=HIGH", "--", str(path)]), 0)
            self.assertEqual(output.getvalue(), "")

    def test_utf16_boms_do_not_hide_secrets(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp, "utf16.txt")
            for bom, encoding in ((codecs.BOM_UTF16_LE, "utf-16-le"), (codecs.BOM_UTF16_BE, "utf-16-be")):
                path.write_bytes(bom + 'password = "DemoPass!"'.encode(encoding))
                with self.subTest(encoding=encoding), redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(main(["--fail-on=HIGH", "--", str(path)]), 1)
                    self.assertIn("HIGH Hardcoded Password", output.getvalue())
                    self.assertNotIn("DemoPass!", output.getvalue())
