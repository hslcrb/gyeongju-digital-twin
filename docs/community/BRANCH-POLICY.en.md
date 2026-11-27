# Branch cleanup policy

[한국어](BRANCH-POLICY.ko.md) · English · [日本語](BRANCH-POLICY.ja.md)

`main` is the default branch and is never a cleanup target. Give temporary branches names that describe their purpose and use the following checks after their changes land. This document describes cleanup; it does not change GitHub branch protection settings.

1. Exclude the default branch, branches covered by protection or rules, and both source and target branches of open pull requests. Check all three on GitHub again before making changes.
2. List a branch as a deletion candidate only if its exact full tip SHA is reachable from the current `main` commit. A closed PR, squash merge, or rebase merge alone is not enough. Retain distinct commit history even if two patches look alike.
3. Immediately before deleting, recheck the remote tip and delete only against the audited SHA. Skip the branch if the tip moved or its status cannot be verified.
4. Verify the deleted and retained branches on GitHub afterward. Record the audited `main` SHA, deleted branch names and tip SHAs, and retention reasons.

## Cleanup record · November 27★, 2026

We removed 113 of 118 remote branch references. Each tip was checked against the full Git ancestry of the baseline main; each GitHub row was checked again for branch status and zero commits ahead. A fresh remote listing confirmed five branches remained.

- Baseline main: `2333e8376558f46a7569b86ce5be0a4da04e6691`
- [Complete record of branch names and tip SHAs](../archive/2026-11-27-branch-refs.tsv)

### Retained branches

| Branch | Why retained |
| --- | --- |
| `codex/20261126-detail-viewer` | One unique commit; post-#6 marker |
| `codex/20261126-review-bundle` | One unique commit; post-#7 marker |
| `docs/verify-single-blender-world` | Two unique commits for scene and documentation verification |
| `feat/gyeongju-night-transit-heritage-09` | One unique commit for facade masking |
| `main` | Default branch |
