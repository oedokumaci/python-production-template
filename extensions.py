from __future__ import annotations

import json
import re
import subprocess
import unicodedata
from datetime import date
from typing import Any, cast

from copier_templates_extensions import ContextHook
from jinja2 import Environment
from jinja2.ext import Extension


def _git_config(key: str, default: str) -> str:
    try:
        result = subprocess.run(["git", "config", "--get", key], check=True, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return default
    return result.stdout.strip() or default


def git_user_name(default: str) -> str:
    return _git_config("user.name", default)


def git_user_email(default: str) -> str:
    return _git_config("user.email", default)


def slugify(value: object, separator: str = "-") -> str:
    value = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^\w\s-]", "", value.lower())
    return re.sub(r"[-_\s]+", separator, value).strip("-_")


class GitExtension(Extension):
    def __init__(self, environment: Environment) -> None:
        super().__init__(environment)
        environment.filters["git_user_name"] = git_user_name
        environment.filters["git_user_email"] = git_user_email


class SlugifyExtension(Extension):
    def __init__(self, environment: Environment) -> None:
        super().__init__(environment)
        environment.filters["slugify"] = slugify


class CurrentYearExtension(Extension):
    def __init__(self, environment: Environment) -> None:
        super().__init__(environment)
        # Jinja infers its globals from the built-ins, but extensions may register any template value.
        cast("dict[str, object]", environment.globals)["current_year"] = date.today().year


class GitHubIDsforGiscusExtension(ContextHook):
    repo_placeholder = "REPLACE WITH REPOSITORY NODE ID"
    category_placeholder = "REPLACE WITH DISCUSSION CATEGORY ID"
    update = False
    query = """
    query($owner: String!, $name: String!) {
        repository(owner: $owner, name: $name) {
            id
            discussionCategories(first: 100) { nodes { id name } }
        }
    }
    """

    def hook(self, context: dict[str, Any]) -> None:
        owner = context.get("repository_namespace")
        name = context.get("repository_name")
        if owner is None or name is None:
            return
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", owner):
            raise ValueError("Invalid GitHub repository owner")
        if name in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", name):
            raise ValueError("Invalid GitHub repository name")

        if getattr(self, "_repository", None) != (owner, name):
            self._repository = (owner, name)
            self.repo_id = self.repo_placeholder
            self.category_id = self.category_placeholder
            try:
                result = subprocess.run(
                    [
                        "gh",
                        "api",
                        "--hostname",
                        "github.com",
                        "graphql",
                        "-f",
                        f"query={self.query}",
                        "-f",
                        f"owner={owner}",
                        "-f",
                        f"name={name}",
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                repository = json.loads(result.stdout)["data"]["repository"] or {}
                self.repo_id = repository.get("id") or self.repo_placeholder
                for category in repository.get("discussionCategories", {}).get("nodes", []):
                    if category["name"] == "Documentation":
                        self.category_id = category["id"]
                        break
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
                pass  # Giscus is optional, including when generating offline.
        context["giscus_repo_id"] = self.repo_id
        context["giscus_discussion_category_id"] = self.category_id
