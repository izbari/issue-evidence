# Issue Evidence

A skill for Claude Code and Codex that helps you decide whether an open-source tool is worth building. It collects public GitHub issues and comments. The agent reads the evidence, separates first-hand accounts from votes and cross-posts, and checks existing tools against the reported workflow.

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
