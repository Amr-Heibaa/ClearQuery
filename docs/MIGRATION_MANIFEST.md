# Migration Manifest — Original Repository to ClearQuery

This repository started on a new history. Its first commit is an exact copy of the files on `main` of the original repository, without that repository's Git history (D-51).

## 1. Source and result

| Item | Value |
|---|---|
| Original repository | `https://github.com/Amr-Heibaa/voice-to-sql-egyptian-arabic` (public, unchanged, keeps its full history) |
| Source commit | `b9957dfb19e6537666558217323c5b772ce0fa2b` on `main` |
| Source tree | `7345c47a5090042c7a6ae3f139c9239d230fec9e` |
| Content | 126 files, 22,522,178 bytes; documentation, diagrams and render scripts; no application code |
| Checked | 30 December 2026: `main` of the original repository was still at the source commit |
| New repository | `https://github.com/Amr-Heibaa/ClearQuery` |
| Baseline commit here | `50b325a44c4a25861e39840c2d9a5375d1a59e8a` |

## 2. How to verify

The tree ID is a fingerprint of every file name, mode and byte. Run this in a clone of this repository:

```bash
git rev-parse "50b325a44c4a25861e39840c2d9a5375d1a59e8a^{tree}"
```

It must print `7345c47a5090042c7a6ae3f139c9239d230fec9e`, the same value as this command in a clone of the original repository:

```bash
git rev-parse "b9957dfb19e6537666558217323c5b772ce0fa2b^{tree}"
```

## 3. What was not copied

| Not copied | Where it is |
|---|---|
| Commits, branches, pull requests and reviews before 30 December 2026 | Original repository. Its 15 other branches held no commit that was missing from `main` |
| Who wrote what before the migration | Original repository. The baseline commit records who imported the files, not who wrote them |
| Proof-of-concept code | Separate repository of the owner; it was never part of the original repository |
| Unfinished or unpublished local work | With its author, who brings it in through a normal task branch |
| Private material (Drive, Overleaf, recordings, credentials) | Private team storage |

## 4. The four copies, and which one to use

| Copy | Status |
|---|---|
| `ClearQuery` (this repository) | **Active.** All new work happens here |
| `voice-to-sql-egyptian-arabic` | History. Read only by team agreement; do not open new pull requests there |
| An earlier `ClearQuery` repository, last commit `7d661de4b21ab8d60372ddbf5f032e69578feac4` | Deleted by the owner on purpose and not restored. A local copy is kept as evidence. Not a source for this repository; some CI scripts were reused after review |
| Local mirror and archive of the original repository | Backup kept by the owner |

## 5. References in older documents

Change records up to D-50 mention pull request numbers, commit IDs and branches of the **original** repository. Read `PR #7` or `b9957df` in those files as references to `voice-to-sql-egyptian-arabic`. The records are history and are not rewritten.

Jira keys (`CQP-n`) are unchanged.
