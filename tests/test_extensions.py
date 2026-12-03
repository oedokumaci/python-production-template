import json
import subprocess
import unittest
from unittest.mock import MagicMock, patch

from jinja2 import Environment

from extensions import GitHubIDsforGiscusExtension


class GiscusTest(unittest.TestCase):
    def setUp(self) -> None:
        self.extension = GitHubIDsforGiscusExtension(Environment())

    @patch("extensions.subprocess.run")
    def test_api_receives_separate_owner_and_name(self, run: MagicMock) -> None:
        repo = {"id": "repo-id", "discussionCategories": {"nodes": [{"id": "category-id", "name": "Documentation"}]}}
        run.return_value.stdout = json.dumps({"data": {"repository": repo}})
        context = {"repository_namespace": "example-org", "repository_name": ".github"}
        self.extension.hook(context)
        self.extension.hook(context)
        run.assert_called_once()
        argv = run.call_args.args[0]
        self.assertIn("owner=example-org", argv)
        self.assertIn("name=.github", argv)
        self.assertNotIn("example-org", self.extension.query)
        self.assertFalse(run.call_args.kwargs.get("shell", False))
        self.assertEqual(context["giscus_repo_id"], "repo-id")
        self.assertEqual(context["giscus_discussion_category_id"], "category-id")

    @patch("extensions.subprocess.run")
    def test_invalid_identifiers_never_invoke_gh(self, run: MagicMock) -> None:
        for owner, name in [("bad owner", "project"), ("owner", "../project"), ("owner", "line\nbreak")]:
            with self.subTest(owner=owner, name=name), self.assertRaises(ValueError):
                self.extension.hook({"repository_namespace": owner, "repository_name": name})
        run.assert_not_called()

    @patch("extensions.subprocess.run", side_effect=subprocess.TimeoutExpired("gh", 10))
    def test_optional_lookup_can_time_out(self, _run: MagicMock) -> None:
        context = {"repository_namespace": "owner", "repository_name": "project"}
        self.extension.hook(context)
        self.assertEqual(context["giscus_repo_id"], self.extension.repo_placeholder)
        self.assertEqual(context["giscus_discussion_category_id"], self.extension.category_placeholder)
