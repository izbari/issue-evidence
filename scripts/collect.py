"""Collect public GitHub evidence without credentials or third-party packages."""
import argparse
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def get(path, **params):
    url = "https://api.github.com/" + path + "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": "issue-evidence-prototype"})
    with urlopen(request, timeout=25) as response:
        return json.load(response)


def ref(value):
    match = re.fullmatch(r"([\w.-]+/[\w.-]+)#([1-9][0-9]*)", value, re.ASCII)
    if not match:
        raise argparse.ArgumentTypeError("expected OWNER/REPO#NUMBER")
    return match.groups()


def record(item):
    return {"url": item["html_url"], "author": (item.get("user") or {}).get("login"),
            "created": item["created_at"], "text": item.get("body") or ""}


def collect(repo, number):
    path = f"repos/{repo}/issues/{number}"
    issue = get(path)
    if "pull_request" in issue:
        raise ValueError(f"{repo}#{number} is a pull request")
    comments = []
    if issue["comments"]:
        for page in range(1, 4):
            batch = get(path + "/comments", page=page, per_page=100)
            comments.extend(map(record, batch))
            if len(batch) < 100:
                break
    return {**record(issue), "title": issue["title"], "state": issue["state"],
            "comments": comments, "reported_comments": issue["comments"],
            "partial": len(comments) != issue["comments"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--query")
    group.add_argument("--issue", action="append", type=ref)
    parser.add_argument("--limit", type=int, choices=range(1, 31), default=10)
    args = parser.parse_args()
    if args.query:
        result = get("search/issues", q="is:issue is:public " + args.query, per_page=args.limit)
        return {"total": result["total_count"], "incomplete": result["incomplete_results"],
                "candidates": [{"url": i["html_url"], "title": i["title"], "state": i["state"]}
                               for i in result["items"]]}
    return [collect(*item) for item in dict.fromkeys(args.issue)]


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False, indent=2))
    except (HTTPError, URLError, TimeoutError, ValueError) as error:
        sys.exit(f"GitHub collection failed: {error}")
