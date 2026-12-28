## What this changes

## Checklist
- [ ] All four test suites pass (`python tests/test_smoke.py`, `test_realworld_names.py`, `test_pipeline.py`, `test_move.py`)
- [ ] Parser or matching change? I added the case that was wrong to a test, plus one that must NOT change (books that must not be grouped, authors that must not merge)
- [ ] Shared files are identical in `docker/` and `windows/`
- [ ] I added a line under `## [Unreleased]` in `CHANGELOG.md` (and did not change the version)
- [ ] Copy still never touches the source; Move still only takes approved books and puts everything back on failure
- [ ] No personal paths, NAS names, IP addresses, usernames, API keys or real library data in the diff
