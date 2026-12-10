"""Fail if this clone would write to aquantumofdonuts/sonoplay.

sonoplay-sm6 is an independent fork: only quendistudio/sonoplay-sm6 is writable.
Run from scripts/check.py and the pre-push hook.
"""
from __future__ import annotations

import json
import subprocess
import sys

OUR_REPO = "quendistudio/sonoplay-sm6"
FORBIDDEN_HOST = "aquantumofdonuts/sonoplay"


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8")


def _git_remote_url(name: str) -> str:
    result = _run(["git", "remote", "get-url", name])
    return (result.stdout or "").strip() if result.returncode == 0 else ""


def _normalize(url: str) -> str:
    text = url.lower().removesuffix(".git")
    for prefix in ("https://github.com/", "http://github.com/", "git@github.com:"):
        if text.startswith(prefix):
            return text[len(prefix) :]
    return text


def check_origin() -> list[str]:
    origin = _normalize(_git_remote_url("origin"))
    if origin != OUR_REPO:
        return [f"origin is {origin or '(missing)'}; expected {OUR_REPO}"]
    return []


def check_upstream_push_disabled() -> list[str]:
    push = _run(["git", "remote", "get-url", "--push", "upstream"])
    if push.returncode != 0:
        return []
    url = (push.stdout or "").strip()
    if not url or url in {"no_push", "disabled", "DISABLED"}:
        return []
    if FORBIDDEN_HOST in _normalize(url) or "aquantumofdonuts" in url.lower():
        return [
            f"upstream push URL is {url!r}; set it to no_push "
            f"(git remote set-url --push upstream no_push)"
        ]
    return []


def check_no_open_prs_against_upstream() -> list[str]:
    """Block when an open PR from this fork still targets aquantumofdonuts/sonoplay."""
    if _run(["gh", "auth", "status"]).returncode != 0:
        print("github-boundary: gh not authenticated; skip open-PR scan", flush=True)
        return []
    result = _run(
        [
            "gh",
            "pr",
            "list",
            "--repo",
            FORBIDDEN_HOST,
            "--author",
            "@me",
            "--state",
            "open",
            "--json",
            "number,title,url,headRepository",
        ]
    )
    if result.returncode != 0:
        print(
            f"github-boundary: could not list PRs on {FORBIDDEN_HOST}: "
            f"{(result.stderr or result.stdout).strip()}",
            flush=True,
        )
        return []
    try:
        prs = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        return [f"invalid gh JSON while listing PRs on {FORBIDDEN_HOST}"]
    ours = []
    for pr in prs:
        head = (pr.get("headRepository") or {}).get("nameWithOwner") or ""
        if head == OUR_REPO or "sonoplay-sm6" in head:
            ours.append(pr)
    if not ours:
        return []
    lines = [
        f"open PR against {FORBIDDEN_HOST} (forbidden for this independent fork):"
    ]
    for pr in ours:
        lines.append(f"  #{pr['number']} {pr.get('title')} — {pr.get('url')}")
    lines.append(f"Close it, then open any PR only on {OUR_REPO}.")
    return lines


def check_gh_default_repo() -> list[str]:
    result = _run(["gh", "repo", "view", "--json", "nameWithOwner"])
    if result.returncode != 0:
        return []
    try:
        name = json.loads(result.stdout).get("nameWithOwner", "")
    except json.JSONDecodeError:
        return []
    if name and name != OUR_REPO:
        return [
            f"gh default repo is {name}; expected {OUR_REPO} "
            f"(run: gh repo set-default {OUR_REPO})"
        ]
    return []


def main() -> int:
    errors: list[str] = []
    errors.extend(check_origin())
    errors.extend(check_upstream_push_disabled())
    errors.extend(check_gh_default_repo())
    errors.extend(check_no_open_prs_against_upstream())
    if errors:
        print("github-boundary FAILED:")
        for line in errors:
            print(f"  - {line}")
        return 1
    print(f"github-boundary OK ({OUR_REPO} only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
