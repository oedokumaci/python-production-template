"""Wait for the generated project's push workflow on a specific main-branch commit."""

import argparse
import json
import re
import subprocess
import sys
import time


def wait_for_ci(commit: str, timeout: float = 1200) -> bool:
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Pass the full 40-character commit SHA pushed to the testing repository")
    deadline = time.monotonic() + timeout
    command = [
        "gh",
        "run",
        "list",
        "--repo",
        "oedokumaci/oedokumaci-testing",
        "--workflow",
        "ci.yml",
        "--branch",
        "main",
        "--event",
        "push",
        "--commit",
        commit,
        "--limit",
        "1",
        "--json",
        "headSha,status,conclusion",
    ]
    while (remaining := deadline - time.monotonic()) > 0:
        result = subprocess.run(command, capture_output=True, check=True, text=True, timeout=min(remaining, 30))
        for run in json.loads(result.stdout):
            if run["headSha"] == commit and run["status"] == "completed":
                print(f"{commit}: {run['conclusion']}")
                return run["conclusion"] == "success"
        time.sleep(max(0, min(10, deadline - time.monotonic())))
    raise TimeoutError(f"Timed out waiting for CI on {commit}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit")
    try:
        sys.exit(0 if wait_for_ci(parser.parse_args().commit) else 1)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
