#!/usr/bin/env python3
"""Generate a ready-to-share weekly growth digest from live GitHub snapshots.

Reads:
  - data/tools.json
  - data/history.json
  - data/site-config.json

Writes:
  - data/weekly-digest.md

Usage:
  python3 scripts/generate_weekly_digest.py
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS_PATH = ROOT / "data" / "tools.json"
HISTORY_PATH = ROOT / "data" / "history.json"
CONFIG_PATH = ROOT / "data" / "site-config.json"
OUT_PATH = ROOT / "data" / "weekly-digest.md"


def format_stars(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1000:
        return f"{n / 1000:.1f}k" if n < 100_000 else f"{n / 1000:.0f}k"
    return str(n)


def main() -> int:
    tools_payload = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
    history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    site_url = config.get("siteUrl", "https://tianguozhiwen.github.io/ai-radar-hub/").rstrip("/") + "/"
    updated = tools_payload.get("updated") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    tools = tools_payload.get("tools", [])

    ranked = []
    for tool in tools:
        repo = tool.get("repo", "")
        snapshots = history.get(repo, {})
        dates = sorted(snapshots.keys())
        if len(dates) >= 2:
            prev_date, latest_date = dates[-2], dates[-1]
            delta = int(snapshots[latest_date]) - int(snapshots[prev_date])
        else:
            delta = 0
        ranked.append((delta, tool))

    ranked.sort(key=lambda item: (item[0], int(item[1].get("stars", 0))), reverse=True)
    top5 = ranked[:5]

    lines_x = []
    lines_md = []
    for idx, (delta, tool) in enumerate(top5, start=1):
        name = tool.get("name", repo)
        stars = format_stars(int(tool.get("stars", 0)))
        replaces = tool.get("replaces", "")
        lic = tool.get("license", "")
        sign = f"+{delta:,}" if delta >= 0 else f"{delta:,}"
        lines_x.append(f"{idx}. {name} ({sign}★ | {stars} total) — replaces {replaces}")
        lines_md.append(
            f"| {idx} | **{name}** | `{sign}★` | {stars} | {lic} | {replaces} | [GitHub]({tool.get('github_url', '#')}) |"
        )

    digest = f"""# AI Radar Hub — Weekly Growth Digest ({updated})

Auto-generated from `data/history.json` & `data/tools.json`. Copy-paste ready for X / Reddit / Hacker News.

## Top 5 Fastest-Growing Open-Source AI Tools

| # | Tool | Star Delta | Total Stars | License | Replaces | Link |
|---|---|---|---|---|---|---|
{chr(10).join(lines_md)}

---

## X / Twitter Draft

Top 5 fastest-growing self-hosted AI & automation repos tracked this snapshot ({updated}):

{chr(10).join(lines_x)}

Full 24-tool leaderboard, license checks & SaaS comparisons:
{site_url}

#opensource #selfhosted #ai #localLLM

---

## Reddit / Community Comment Draft

Quick snapshot from the self-hosted AI tools I track weekly ({updated}) — biggest GitHub star movers:

{chr(10).join(f"- **{t.get('name')}** ({('+' if d >= 0 else '')}{d:,}★, {format_stars(int(t.get('stars', 0)))} total, {t.get('license')}) — replaces {t.get('replaces')}" for d, t in top5)}

I put the full table (with live GitHub stars, licenses, and side-by-side comparisons) at {site_url}compare/ and {site_url}alternatives/ if anyone is picking a stack.
"""

    OUT_PATH.write_text(digest, encoding="utf-8")
    print(f"Generated {OUT_PATH.relative_to(ROOT)} (snapshot {updated})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
