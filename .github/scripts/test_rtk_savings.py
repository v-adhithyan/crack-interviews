import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("rtk-savings.sh")


class RtkSavingsTests(unittest.TestCase):
    def run_report(self, command, *, create_db=True):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / "tracking.db"
            if create_db:
                database.touch()
            executable = root / "rtk"
            executable.write_text("#!/bin/sh\n" + command + "\n")
            executable.chmod(0o755)
            env = dict(os.environ, RTK_DB_PATH=str(database))
            env["PATH"] = f"{root}{os.pathsep}{env['PATH']}"
            return subprocess.check_output(["bash", str(SCRIPT)], text=True, env=env)

    def test_formats_the_estimated_savings(self):
        report = self.run_report('echo \'{"summary":{"total_saved":42}}\'')
        self.assertEqual(report, "RTK estimated token savings: 42 tokens.\n")

    def test_skips_runs_without_tracking(self):
        report = self.run_report(
            'echo \'{"summary":{"total_saved":42}}\'', create_db=False
        )
        self.assertEqual(report, "")

    def test_skips_unavailable_or_invalid_gain_data(self):
        for command in ("exit 1", "echo invalid", "echo '{}'", "echo null"):
            with self.subTest(command=command):
                self.assertEqual(self.run_report(command), "")
