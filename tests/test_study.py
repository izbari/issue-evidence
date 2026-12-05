import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from study import compare, investigate, related_repositories


class StudyTests(unittest.TestCase):
    url = "https://github.com/example/project/issues/12"

    def snapshot(self, comments, partial=False):
        return {"issues": {self.url: {"url": self.url, "text": "", "title": "Example",
                         "state": "open", "comments": comments, "partial": partial}}}

    def test_comment_changes_link_to_source(self):
        url = self.url + "#issuecomment-1"
        old = self.snapshot([{"url": url, "text": "waiting"}])
        new = self.snapshot([{"url": url, "text": "released"}])
        self.assertEqual(compare(old, new), [f"Edited comment: {url}"])
        self.assertEqual(compare(old, self.snapshot([], partial=True)), [])
        self.assertEqual(compare(old, {"issues": {}}), [f"Left the search sample: {self.url}"])

    def test_mentions_keep_evidence_and_exclude_attachments(self):
        url = self.url + "#issuecomment-2"
        text = "https://github.com/tool/fix https://github.com/tool/fix/issues/4 https://github.com/user-attachments/files/1"
        self.assertEqual(related_repositories(self.snapshot([{"url": url, "text": text}])),
                         {"tool/fix": {url}})

    def test_overlapping_searches_fetch_once(self):
        search = {"items": [{"html_url": self.url}], "total_count": 1, "incomplete_results": False}
        with patch("study.get", return_value=search), patch("study.collect", return_value={}) as fetch:
            result = investigate(["symptom", "workaround"], 2)
        fetch.assert_called_once_with("example/project", "12")
        self.assertEqual(len(result["searches"]), 2)
