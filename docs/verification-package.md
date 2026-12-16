# StudyFlow D working package

> Historical handoff record (2026-11-06), now included in the repository. Status statements below describe the package at handoff time; current results are produced by `python3 scripts/verify.py` and GitHub Actions.

This directory is a portable Desktop working package, not a pushed Git branch. Application behavior is preserved from the reference code; five planning JSDoc blocks and verification/documentation materials have been revised.

## Start here

- [Final handoff checklist and open items](delivery-checklist.md)
- [Selected-function traceability](traceability.md)
- [Requirement test mapping](test-requirement-map.md)
- [Local operation contract](../contracts/api-v1.yaml)
- [Views and interactions](route-table.md)
- [Verification scope](verification.md)
- [E recording walkthrough](recording-guide-E.md)

## Local verification

Requires Node.js 22+ and Python 3.12+ with no third-party packages:

```sh
python3 scripts/verify.py
```

The GitHub Actions workflow runs the same command after an authorized upload to a repository root. No remote CI pass for this package has been established.

Open `Study Flow/studyflow_modular.html` to inspect the application, or the generated standalone HTML in `build/`. A single real browser smoke sequence is recorded in [docs/browser-smoke.md](browser-smoke.md); complete browser acceptance remains pending. A stable local origin can be provided by `python3 -m http.server 8000 --directory 'Study Flow'`.
