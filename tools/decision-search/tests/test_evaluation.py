"""Check that the downloadable report matches a fresh run of the public search."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1]


class EvaluationReport(unittest.TestCase):
    def test_the_cli_reproduces_the_report_without_using_the_callers_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "callers-cache"
            env = dict(os.environ, AGENT_RECALL_CACHE=str(cache), AGENT_RECALL_PROFILE="unrelated")
            run = subprocess.run([sys.executable, "-I", "-B", str(TOOL / "evaluate.py"), "--html"],
                                 env=env, cwd=tmp, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            self.assertFalse(cache.exists(), "The evaluation used the caller's cache")
            self.assertEqual(run.stdout, (TOOL / "decision-check.html").read_text(encoding="utf-8"))
