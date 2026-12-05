# Issue Evidence

A skill for Claude Code and Codex that helps you decide whether an open-source tool is worth building. It collects public GitHub issues and comments. The agent reads the evidence, separates first-hand accounts from votes and cross-posts, and checks existing tools against the reported workflow.

## Follow an idea over time

Run a study from this checkout using Python alone. Combine a symptom query with a workaround query. Issues matched by both searches are fetched once.

```sh
python3 scripts/study.py --snapshot captions.json --limit 2 \
  --query 'repo:yt-dlp/yt-dlp "rolling" "subtitles"' \
  --query 'repo:SubtitleEdit/subtitleedit "overlapping timestamps"' > first.md
```

Open `first.md` for the search coverage and source links. Give `captions.json` to your agent to inspect the reports and proposed fixes. Later, refresh the same study:

```sh
python3 scripts/study.py --snapshot captions.json > changes.md
```

The report links new or edited comments, flags changed issue bodies and separates issues entering or leaving the search sample. The snapshot advances after a successful collection. Keep a copy if you need the earlier evidence. GitHub's search ranking and the per-query limit affect coverage.

## Install

With Git and Python 3.9 or newer installed, clone into your personal skills directory. For Claude Code:

```sh
git clone https://github.com/izbari/issue-evidence.git ~/.claude/skills/issue-evidence
```

For Codex, use `~/.codex/skills/issue-evidence` as the destination. Start a new session and ask:

> Use issue-evidence to investigate repeated lines in YouTube captions. Find independent reports, compare existing fixes, and tell me what still needs testing.

## Try the collector directly

From the cloned directory:

```sh
python3 scripts/collect.py --issue 'yt-dlp/yt-dlp#1734' --issue 'SubtitleEdit/subtitleedit#10444'
```

The command prints JSON. It reads public GitHub data without credentials. Each issue includes up to 300 comments and a partial-result flag. GitHub rate limits apply.

## Worked example

Two subtitle reports initially sounded alike. One concerned repeated lines in rolling captions. The other involved different lines displayed simultaneously. An existing tool removed the rolling repetitions, but produced four reversed time intervals on the second user's sample. [Evidence, limitations and reproduction steps](examples/captions.md)
