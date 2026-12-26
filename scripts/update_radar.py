#!/usr/bin/env python3
"""Fetch live GitHub metrics for curated self-hosted AI & automation tools.

Writes:
  - data/tools.json    (consumed by the static leaderboard UI)
  - data/history.json  (stores daily/weekly star snapshots for real WoW growth)

Usage:
  python3 scripts/update_radar.py
  GITHUB_TOKEN=ghp_xxx python3 scripts/update_radar.py
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "data" / "catalog.json"
TOOLS_PATH = ROOT / "data" / "tools.json"
HISTORY_PATH = ROOT / "data" / "history.json"


def fetch_github_repo(repo: str, token: str | None) -> dict | None:
    url = f"https://api.github.com/repos/{repo}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "ai-radar-hub-updater/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    last_exc: Exception | None = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_exc = exc
            if attempt < 2:
                time.sleep(0.8 * (attempt + 1))
    print(f"[warn] failed to fetch {repo}: {last_exc}", file=sys.stderr)
    return None


def compute_momentum(stars: int, delta_stars: int | None, pushed_at: str | None) -> tuple[int, str]:
    days_since_push = 30
    if pushed_at:
        try:
            pushed_dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
            days_since_push = max(0, (datetime.now(timezone.utc) - pushed_dt).days)
        except ValueError:
            pass

    activity_bonus = 20 if days_since_push <= 3 else 14 if days_since_push <= 14 else 6
    if stars >= 100_000:
        base = 76
    elif stars >= 50_000:
        base = 70
    elif stars >= 20_000:
        base = 63
    elif stars >= 10_000:
        base = 56
    else:
        base = 48

    growth_bonus = 0
    if delta_stars is not None and delta_stars > 0:
        growth_bonus = min(10, max(1, delta_stars // 100))
        trend = f"+{delta_stars:,}★/wk"
    elif days_since_push <= 2:
        trend = "Active today"
    elif days_since_push <= 7:
        trend = f"Active {days_since_push}d ago"
    else:
        trend = f"Updated {days_since_push}d ago"

    score = min(99, base + activity_bonus + growth_bonus)
    return score, trend


def main() -> int:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    history: dict[str, dict[str, int]] = {}
    if HISTORY_PATH.exists():
        try:
            history = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            history = {}

    existing_by_repo: dict[str, dict] = {}
    if TOOLS_PATH.exists():
        try:
            prev = json.loads(TOOLS_PATH.read_text(encoding="utf-8"))
            for item in prev.get("tools", []):
                if item.get("repo"):
                    existing_by_repo[item["repo"]] = item
        except json.JSONDecodeError:
            pass

    token = os.environ.get("GITHUB_TOKEN") or None
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results = []
    fetched_ok = 0

    with ThreadPoolExecutor(max_workers=4) as pool:
        fetched_map = dict(
            zip(
                [e["repo"] for e in catalog],
                pool.map(lambda e: fetch_github_repo(e["repo"], token), catalog),
            )
        )

    for entry in catalog:
        repo = entry["repo"]
        gh = fetched_map.get(repo)
        prev_item = existing_by_repo.get(repo, {})

        if gh:
            fetched_ok += 1
            stars = int(gh.get("stargazers_count", 0))
            forks = int(gh.get("forks_count", 0))
            pushed_at = gh.get("pushed_at")
            lic = (gh.get("license") or {}).get("spdx_id") or entry.get("license", "Open Source")
            if lic == "NOASSERTION":
                lic = entry.get("license", "Fair-Code / Custom")
        else:
            stars = int(prev_item.get("stars", entry.get("fallback_stars", 0)))
            forks = int(prev_item.get("forks", 0))
            pushed_at = prev_item.get("pushed_at")
            lic = prev_item.get("license", entry.get("license", "Open Source"))

        repo_hist = history.setdefault(repo, {})
        prev_dates = sorted(d for d in repo_hist.keys() if d < today)
        delta_stars = None
        if prev_dates and stars > 0:
            ref_date = prev_dates[-1]
            delta_stars = max(0, stars - int(repo_hist[ref_date]))
        if stars > 0:
            repo_hist[today] = stars
            # Keep last 12 snapshots per repo
            for old_date in sorted(repo_hist.keys())[:-12]:
                del repo_hist[old_date]

        score, trend = compute_momentum(stars, delta_stars, pushed_at)

        results.append(
            {
                "name": entry["name"],
                "repo": repo,
                "category": entry["category"],
                "pricing": entry["pricing"],
                "self_hostable": bool(entry.get("self_hostable", True)),
                "replaces": entry["replaces"],
                "license": lic,
                "stars": stars,
                "forks": forks,
                "score": score,
                "trend": trend,
                "pushed_at": pushed_at,
                "note": entry["note"],
                "url": entry["url"],
                "github_url": f"https://github.com/{repo}",
            }
        )

    results.sort(key=lambda x: (-x["score"], -x["stars"], x["name"].lower()))

    payload = {
        "updated": today,
        "source": "GitHub Live API",
        "fetched_count": fetched_ok,
        "total_count": len(results),
        "tools": results,
    }

    TOOLS_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    HISTORY_PATH.write_text(json.dumps(history, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {TOOLS_PATH} ({fetched_ok}/{len(results)} live from GitHub)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
