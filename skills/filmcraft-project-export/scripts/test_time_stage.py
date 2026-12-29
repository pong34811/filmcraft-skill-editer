import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TIMER = Path(__file__).with_name("time_stage.py")


class StageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.job = Path(temp.name) / "งาน 1"
        self.job.mkdir()
        self.log = self.job / "_qc" / "timing.jsonl"

    def invoke(self, stage, *cmd):
        return subprocess.run(
            [sys.executable, TIMER, "--job", self.job, stage, "--", *cmd],
            capture_output=True, text=True, encoding="utf-8",
        )

    def test_append_and_forward(self):
        stages = ["asr", "align", "export", "qc", "copy"]
        for i, stage in enumerate(stages):
            result = self.invoke(stage, "python", "-c",
                                 "import sys; print(sys.executable); sys.exit(int(sys.argv[1]))",
                                 str(i), "secret")
            self.assertEqual(result.returncode, i, result.stderr)
            self.assertEqual(result.stdout.strip(), sys.executable)
        raw = self.log.read_text(encoding="utf-8")
        self.assertNotIn("secret", raw)
        rows = [json.loads(line) for line in raw.splitlines()]
        self.assertEqual([r["stage"] for r in rows], stages)
        self.assertEqual([r["exit_code"] for r in rows], list(range(5)))
        self.assertTrue(all(r["elapsed_s"] >= 0 and r["started_utc"] for r in rows))

    def test_missing_executable(self):
        self.assertEqual(self.invoke("qc", str(self.job / "missing")).returncode, 127)
        self.assertEqual(json.loads(self.log.read_text())["exit_code"], 127)

    def test_log_error_preserves_command_status(self):
        self.log.parent.touch()
        result = self.invoke("qc", "python", "-c", "raise SystemExit(7)")
        self.assertEqual(result.returncode, 7)
        self.assertIn("WARNING", result.stderr)

    def test_invalid_input(self):
        self.assertEqual(self.invoke("unknown", "python").returncode, 2)
        self.assertEqual(self.invoke("qc").returncode, 2)
        self.assertFalse(self.log.exists())
