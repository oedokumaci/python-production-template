"""Check the registry artifacts in a freshly generated project's uv lockfile."""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import tomllib


def check_lock(path: Path) -> None:
    with path.open("rb") as stream:
        lock = tomllib.load(stream)
    options = lock["options"]
    if options.get("exclude-newer-span") != "P30D":
        raise ValueError("Generated uv.lock must record the 30-day dependency cooldown")
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    exceptions = options.get("exclude-newer-package", {})
    for package in lock["package"]:
        if "registry" not in package["source"]:
            continue
        name = package["name"]
        limit = datetime.fromisoformat(exceptions[name]) if name in exceptions else cutoff
        artifacts = list(package.get("wheels", []))
        if "sdist" in package:
            artifacts.append(package["sdist"])
        for artifact in artifacts:
            if datetime.fromisoformat(artifact["upload-time"]) > limit:
                raise ValueError(f"{name}=={package['version']} exceeds its dependency cutoff")


if __name__ == "__main__":
    check_lock(Path(sys.argv[1]))
