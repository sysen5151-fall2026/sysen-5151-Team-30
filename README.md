# StudyFlow

**Cornell University — SYSEN 5151: Foundations of Systems Engineering · Project Team 30 · Fall 2026**

StudyFlow is a study-planning system for college students. It turns academic tasks, deadlines, workload estimates and available study time into a prioritized, feasible study plan, and tells the student how many minutes do not fit.

---

## 1. Quick start (no installation)

The final product is a single HTML file. No build step, server, account or API key is needed.

```bash
git clone https://github.com/sysen5151-fall2026/sysen-5151-Team-30.git
cd sysen-5151-Team-30
open "Study Flow/StudyFlow-Final.html"        # macOS; or double-click the file in any desktop browser
```

Tested in current Google Chrome. Data is saved in the browser's local storage only.

> **Important — fixed demo clock.** The final build uses a fixed rehearsal clock, **Mon Nov 30 2026, 7:00 AM ET**, so that the demo is reproducible. The planner looks one week ahead, so the planning window is **Nov 30 – Dec 6, 2026**. When you add your own tasks, use deadlines inside that window; tasks due later are shown as *not scheduled in this window* rather than as missed deadlines.

### Suggested walkthrough (about 3 minutes)

1. Skip or follow the built-in **Demo tour**. The seeded *Member* workspace already contains tasks, weekly study windows and dated commitments.
2. **Tasks** — add a task (name, deadline, workload in minutes). Saving recalculates the plan immediately.
3. **Capacity** — study windows repeat weekly; fixed commitments are dated events subtracted from those windows. Add a 30-minute meeting on Monday morning and watch the affected session move.
4. **Study plan** — sessions of at most 90 minutes, placed before each deadline, never overlapping, never outside available time. Unscheduled minutes are reported per task.
5. **What-if** — preview "+30 / +60 min per day" or a different deadline on a copy of the data; nothing changes until **Apply**, and the last change can be undone.
6. **Command center** — the prioritized next task with its deadline, remaining work and rule-based rationale.

---

## 2. What the product does

| Capability | How it works | Stakeholder requirement |
|---|---|---|
| Next-task recommendation | Score = 0.62 × deadline urgency + 0.38 × workload pressure; ties broken by earlier deadline, then more remaining work, then a fixed ID | SR-01 |
| Feasible study plan | Greedy, deterministic allocation in priority order into the earliest free time before each deadline, blocks ≤ 90 min, 7-day horizon; overlapping windows are merged | SR-02 |
| Replanning | Every saved change to a task, deadline, workload, completion or availability rebuilds the whole week | SR-03 |
| Shortfall reporting | Work that does not fit is reported in minutes per task; overdue tasks are flagged and not scheduled | SR-04 |
| Guided first use | Seeded workspace and demo tour | SR-05 |
| Saved data | Browser local storage, JSON export/import, undo of the last change | SR-06 |
| Data separation | Local workspaces (not login accounts); nothing is sent to a server | SR-07 |
| Explainable, repeatable rules | Same inputs + same clock → same plan and rationale | SR-08 |

**Scope.** The MVP uses manual student input. LMS import, external calendar sync and an LLM assistant appear in the system context model as future external interfaces; the final build does not depend on them (requirement 2.3.4). An optional local-LLM advisory prototype is kept separately in [`extensions/llm-advice`](extensions/llm-advice/README.md).

**Known limitations** (also recorded as model–build divergences): no separate *Review / Confirm plan* step — saving inputs replans directly (UC.3.11, 1.4.6); the allocation function ranks tasks internally instead of receiving the Prioritized Task Set (CR-6); no breaks or load balancing; commitments are single dated events; workspaces are local, not authenticated users (2.1.3 / CR-17); no study with real students has been run yet (SR-05 / AC-05).

---

## 3. Repository structure

```text
sysen-5151-Team-30/
├── README.md
├── Study Flow/
│   ├── StudyFlow-Final.html        ← FINAL PRODUCT (single file, shown at the final demo)
│   ├── studyflow_modular.html      ← modular build 3.0-fixed (loads js/), used by the automated tests
│   ├── js/                         ← planning.js · storage.js · app.js
│   ├── SPEC.md                     ← needs, requirements, MOEs/MOS, acceptance criteria, contracts, traceability
│   ├── Innoslate log/              ← dated Innoslate XML exports (Sep 18, Oct 5, Dec 16 final)
│   └── archive/                    ← earlier walking skeleton (v2)
├── tests/ · scripts/ · contracts/  ← requirement-named tests, verification runner, local operation contract
├── docs/                           ← traceability, test→requirement map, routes, browser smoke evidence
├── model/                          ← Innoslate baseline used by the traceability checker
├── evidence/verification/          ← recorded output of the verification run
├── .github/workflows/verify.yml    ← CI: runs scripts/verify.py on every push
├── measurements/uc3/               ← Chapter 10 UC.3 measurements (Playwright script, raw runs, figures)
└── extensions/llm-advice/          ← optional local-LLM advice prototype with live acceptance evidence
```

---

## 4. Automated verification

Requires **Node.js 22+** and **Python 3.12+**; no third-party packages.

```bash
python3 scripts/verify.py
```

This checks JavaScript syntax, model / code / test / contract references against the Innoslate baseline, runs the **31 requirement-named tests** (Python unittest driving the real JavaScript through Node) and assembles a portable standalone HTML into `build/`. Results are written to `evidence/ci-summary.json` and `evidence/verification.log`; the same command runs in GitHub Actions.

- Test → requirement mapping: [docs/test-requirement-map.md](docs/test-requirement-map.md)
- Function → module → requirement → test trace for F.1.5: [docs/traceability.md](docs/traceability.md)
- Verification scope and open items: [docs/verification.md](docs/verification.md), [docs/delivery-checklist.md](docs/delivery-checklist.md)

> **Scope of the evidence.** The automated tests exercise the modular build 3.0-fixed (`studyflow_modular.html` + `js/`). The final single-file build (`StudyFlow-Final.html`) shares the same planning rules and was verified by demonstration at the final demo; the automated suite has not been re-run against it.

### Chapter 10 measurements

[`measurements/uc3`](measurements/uc3/README.md) contains the Playwright script, the exact demo revision measured (3.0), 60 recorded runs (30 paired input sets) for the two UC.3 scenarios, the participant-boundary pass, and the scripts for Figure 10-5 and the Q2 sensitivity analysis. In all runs there were zero overlapping sessions, zero sessions outside availability and zero sessions after a deadline. SHA-256 hashes for every file are listed in that README.

---

## 5. Model-to-product linkage

StudyFlow is modeled in **Innoslate** (exports in `Study Flow/Innoslate log/`; the live project is shared with the course staff). The model covers system context, OpsCon, use cases (UC.1–UC.10), action and sequence diagrams, stakeholder needs N-01–N-10, stakeholder requirements SR-01–SR-10, system requirements 1.0–2.3.4, the functional hierarchy F.1.1–F.1.6 (F.1.5 decomposed to F.1.5.1–F.1.5.5), the physical architecture C.2.1–C.2.6, architecture alternatives ALT-A / ALT-B, component requirements CR-1–CR-18, verification test cases VT-*, measures MOP-01–MOP-03 and risks R-01–R-04.

```text
N-01  Students need to see which task to work on next
  ↓
SR-01 Prioritize next task
  ↓
1.4.4 Calculate Task Priorities  →  F.1.4  →  C.2.4 Task Priority Subsystem
  ↓
VT-1.4.4 / AC-01  ←  tests: test_SR_01_priority_fixed_scenarios
  ↓
Next-task card in StudyFlow-Final.html (getRanked / scoreTask)
```

Each first-level function F.1.1–F.1.6 is performed by one subsystem C.2.1–C.2.6. The full specification and trace tables are in [Study Flow/SPEC.md](Study%20Flow/SPEC.md).

---

## 6. Team

Ming Gong · Sean Hang · Xinrui Hu · Yifei Hua · Julian Jiang · Yilin Zhao
