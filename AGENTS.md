# Agent / maintainer boundaries (sonoplay-sm6)

This repository is an **independent** fork. Do not treat it as a contribution branch of upstream SonoPlay.

## Writable remote

Only: **https://github.com/quendistudio/sonoplay-sm6** (`origin`).

## Forbidden

- Opening, updating, or leaving open any PR against `aquantumofdonuts/sonoplay`
- Pushing to `upstream` / `aquantumofdonuts/sonoplay`
- Using `gh` without `--repo quendistudio/sonoplay-sm6` when the default might be wrong

## Allowed

- Fetch-only comparison with upstream tag `1.2.1` (or other tags) via the `upstream` remote
- PRs, pushes, releases, and Actions only on `quendistudio/sonoplay-sm6`

Enforced by `python scripts/check_github_boundary.py` (also run from `scripts/check.py` / pre-push).
