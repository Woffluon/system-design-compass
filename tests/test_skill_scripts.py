"""Unit tests for the bundled Python 3 stdlib skill verification scripts."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "system-design-compass" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import capacity_check  # noqa: E402
import check_deliverable  # noqa: E402


class CapacityCheckTests(unittest.TestCase):
    def test_draining_queue_computes_amplification_and_clear_time(self) -> None:
        exit_code, stdout, stderr = self._run_cli([
            "--arrival-rate", "600",
            "--unit", "min",
            "--duplicate-fraction", "0.2",
            "--retry-factor", "0.25",
            "--workers", "4",
            "--failure-allowance", "0.25",
            "--worker-rate", "600",
            "--backlog", "150",
        ])
        self.assertEqual(exit_code, 0, stderr)
        payload = json.loads(stdout)
        self.assertTrue(payload["drains"])
        self.assertEqual(payload["unique_arrival_per_s"], 10.0)
        self.assertEqual(payload["accepted_per_s"], 12.0)
        self.assertEqual(payload["peak_attempt_demand_per_s"], 15.0)
        self.assertEqual(payload["available_workers"], 3.0)
        self.assertEqual(payload["degraded_attempt_capacity_per_s"], 30.0)
        self.assertEqual(payload["net_attempt_drain_per_s"], 15.0)
        self.assertEqual(payload["time_to_clear_backlog_s"], 10.0)

    def test_non_draining_queue_returns_exit_one_and_unbounded_markdown(self) -> None:
        exit_code, stdout, _ = self._run_cli([
            "--arrival-rate", "10",
            "--retry-factor", "0.5",
            "--workers", "2",
            "--worker-rate", "5",
            "--format", "markdown",
        ])
        self.assertEqual(exit_code, 1)
        self.assertIn("UNBOUNDED (degraded_capacity <= peak_demand)", stdout)

    def test_invalid_inputs_return_exit_two(self) -> None:
        for extra in (
            ["--arrival-rate", "-1", "--workers", "1", "--worker-rate", "1"],
            ["--arrival-rate", "1", "--workers", "0", "--worker-rate", "1"],
            ["--arrival-rate", "1", "--workers", "1", "--worker-rate", "1", "--failure-allowance", "1.0"],
            ["--arrival-rate", "nan", "--workers", "1", "--worker-rate", "1"],
        ):
            with self.subTest(extra=extra):
                exit_code, _, stderr = self._run_cli(extra)
                self.assertEqual(exit_code, 2)
                self.assertIn("ERROR:", stderr)

    @staticmethod
    def _run_cli(argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = capacity_check.main(argv)
        return code, out.getvalue(), err.getvalue()


class CheckDeliverableTests(unittest.TestCase):
    def test_valid_adr_within_target_band_passes_strict_mode(self) -> None:
        body = (
            "Status: Proposed\n"
            "Authoritative state owner: orders database.\n"
            "Violating event sequence: worker crashes after capture.\n"
            "Fault schedule: drop socket for 15s.\n"
            "Pass/fail oracle: exactly one charge settled.\n "
            + " ".join(["detail"] * 130)
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "adr.md"
            path.write_text(body, encoding="utf-8")
            exit_code, stdout, stderr = self._run_cli([
                "--kind", "adr", "--input", str(path), "--strict-adr-words", "--format", "json",
            ])
        self.assertEqual(exit_code, 0, stderr)
        report = json.loads(stdout)
        self.assertTrue(report["passed"])
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["warnings"], [])

    def test_migration_rejects_date_based_rollback_and_postmortem_requires_action_class(self) -> None:
        exit_code, stdout, _ = self._run_stdin(
            ["--kind", "migration", "--input", "-", "--format", "json"],
            "Proposed plan. Authoritative state owner: v2 db. Mixed-version drill passes. "
            "Pass/fail oracle: zero legacy traffic. Rollback old schema after 7 days.",
        )
        self.assertEqual(exit_code, 1)
        report = json.loads(stdout)
        self.assertFalse(report["passed"])
        self.assertTrue(any("date/day-based" in item for item in report["failures"]))

        pm_code, pm_out, _ = self._run_stdin(
            ["--kind", "postmortem", "--input", "-"],
            "UTC timeline 12:00. Fault schedule: timeout storm. Pass/fail oracle: bounded retry.",
        )
        self.assertEqual(pm_code, 1)
        self.assertIn("missing required contract element: action_class", pm_out)

    def test_missing_or_empty_input_returns_exit_two(self) -> None:
        missing_code, _, missing_err = self._run_cli(["--kind", "review", "--input", "does-not-exist.md"])
        self.assertEqual(missing_code, 2)
        self.assertIn("ERROR:", missing_err)

        empty_code, _, empty_err = self._run_stdin(["--kind", "review", "--input", "-"], "   \n")
        self.assertEqual(empty_code, 2)
        self.assertIn("empty", empty_err)

    @staticmethod
    def _run_cli(argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = check_deliverable.main(argv)
        return code, out.getvalue(), err.getvalue()

    @staticmethod
    def _run_stdin(argv: list[str], stdin_text: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with patch.object(sys, "stdin", io.StringIO(stdin_text)), redirect_stdout(out), redirect_stderr(err):
            code = check_deliverable.main(argv)
        return code, out.getvalue(), err.getvalue()


if __name__ == "__main__":
    unittest.main()
