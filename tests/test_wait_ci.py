import json
import unittest
from unittest.mock import MagicMock, patch

from wait_ci import wait_for_ci


class WaitForCITest(unittest.TestCase):
    @patch("wait_ci.subprocess.run")
    def test_only_matching_run_can_pass(self, run: MagicMock) -> None:
        commit = "a" * 40
        run.return_value.stdout = json.dumps(
            [
                {"headSha": "b" * 40, "status": "completed", "conclusion": "success"},
                {"headSha": commit, "status": "completed", "conclusion": "failure"},
            ]
        )
        self.assertFalse(wait_for_ci(commit))
        self.assertIn(commit, run.call_args.args[0])

    @patch("wait_ci.subprocess.run")
    def test_full_sha_and_deadline(self, run: MagicMock) -> None:
        with self.assertRaises(ValueError):
            wait_for_ci("main")
        with self.assertRaises(TimeoutError):
            wait_for_ci("a" * 40, timeout=0)
        run.assert_not_called()
