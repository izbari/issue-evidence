"""Search public issues, save the evidence and compare successive studies."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from datetime import datetime, timezone
from urllib.error import URLError

from collect import collect, get


def investigate(queries, limit):
    sources = {}
    searches = []
    for query in dict.fromkeys(queries):
        result = get("search/issues", q="is:public is:issue " + query, per_page=limit)
        urls = []
        for item in result["items"]:
            if "pull_request" in item:
                continue
            url = item["html_url"]
            match = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/([1-9]\d*)", url)
            if not match:
                raise ValueError("Unexpected GitHub issue URL")
            if url not in sources:
                sources[url] = collect(*match.groups())
            urls.append(url)
        searches.append({"query": query, "total": result["total_count"],
                         "incomplete": result["incomplete_results"], "urls": urls})
    return {"version": 1, "at": datetime.now(timezone.utc).isoformat(),
            "limit": limit, "searches": searches, "issues": sources}


def compare(old, new):
    previous, current = old["issues"], new["issues"]
    changes = []
    for url, issue in current.items():
        if url not in previous:
            changes.append(f"Entered the sample: {url}")
            continue
        prior = previous[url]
        for key in ("state", "title", "text"):
            if issue[key] != prior[key]:
                changes.append(f"Issue {key} changed: {url}")
        before = {c["url"]: c["text"] for c in prior["comments"]}
        after = {c["url"]: c["text"] for c in issue["comments"]}
        changes.extend(f"Newly observed comment: {u}" for u in after.keys() - before.keys())
        changes.extend(f"Edited comment: {u}" for u in after.keys() & before.keys()
                       if after[u] != before[u])
        if not (issue["partial"] or prior["partial"]):
            changes.extend(f"Comment no longer present: {u}" for u in before.keys() - after.keys())
    changes.extend(f"Left the search sample: {u}" for u in previous.keys() - current.keys())
    return sorted(changes)


def related_repositories(snapshot):
    """Index external GitHub repository mentions without following issue-supplied links."""
    links = {}
    pattern = re.compile(r"https://github\.com/([a-z0-9-]+/[a-z0-9_.-]+)", re.I)
    for issue in snapshot["issues"].values():
        own_repo = "/".join(issue["url"].split("/")[3:5]).lower()
        for entry in [issue, *issue["comments"]]:
            for match in pattern.finditer(entry["text"]):
                repo = match[1].rstrip(".").removesuffix(".git").lower()
                if repo == own_repo or repo.split("/")[0] in {"user-attachments", "orgs", "users", "features", "topics", "settings"}:
                    continue
                links.setdefault(repo, set()).add(entry["url"])
    return links


def report(snapshot, prior):
    lines = ["# GitHub evidence study", "", f"Collected {snapshot['at']}", "", "## Search coverage", ""]
    for search in snapshot["searches"]:
        note = " (GitHub reports incomplete results)" if search["incomplete"] else ""
        lines.append(f"- {search['query']} — sampled {len(search['urls'])} of {search['total']}{note}")
    if prior is not None:
        lines.extend(["", "## Changes since the previous run", ""])
        lines.extend("- " + change for change in (compare(prior, snapshot) or ["No observed changes."]))
    lines.extend(["", "## Sources to review", ""])
    for url, issue in snapshot["issues"].items():
        lines.append(f"- {url} — {issue['state']}, {len(issue['comments'])} comments collected"
                     + (" (partial)" if issue["partial"] else ""))
    mentions = related_repositories(snapshot)
    if mentions:
        lines.extend(["", "## Repository mentions to verify", ""])
        for repo, urls in sorted(mentions.items()):
            citations = ", ".join(f"[source {i}]({u})" for i, u in enumerate(sorted(urls), 1))
            lines.append(f"- https://github.com/{repo} — {citations}")
    lines.extend(["", "Open the saved JSON for the original accounts and comment links. "
                  "Check independent reports, workarounds and existing tools before recommending a build."])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", action="append", help="repeat for alternate terms")
    parser.add_argument("--limit", type=int, choices=range(1, 11), help="issues per query (default 3)")
    parser.add_argument("--snapshot", required=True, type=Path)
    args = parser.parse_args()
    prior = None
    if args.snapshot.exists():
        prior = json.loads(args.snapshot.read_text(encoding="utf-8"))
        if not isinstance(prior, dict) or prior.get("version") != 1:
            parser.error("unrecognized snapshot; choose another file")
        queries = [s["query"] for s in prior["searches"]]
        if (args.query and list(dict.fromkeys(args.query)) != queries
                or args.limit is not None and args.limit != prior["limit"]):
            parser.error("use a new snapshot file for a different search or limit")
        limit = prior["limit"]
    else:
        if not args.query:
            parser.error("the first run needs at least one --query")
        queries, limit = args.query, args.limit or 3
    snapshot = investigate(queries, limit)
    output = report(snapshot, prior)
    with tempfile.NamedTemporaryFile(dir=args.snapshot.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, args.snapshot)
    finally:
        tmp.unlink(missing_ok=True)
    print(output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, URLError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Study failed: {error}")
