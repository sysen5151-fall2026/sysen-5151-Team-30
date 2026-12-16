# Optional extension — local LLM study advice (prototype)

**This is not the final product.** The final product is [`Study Flow/StudyFlow-Final.html`](../../Study%20Flow/StudyFlow-Final.html), which works without any LLM. This folder keeps the optional advisory prototype that exercises requirement AI-01 and the model's integration sequence 13.2 (*Request Advice → Validate Model Reply*).

## What it is

- A small Python standard-library server (`server.py`) that serves the UI and one endpoint, `POST /api/advice`, which calls a **local** Ollama model (`qwen2.5:1.5b-instruct`).
- The rule-based planner remains authoritative. Only anonymous session IDs, times, durations and aggregate unscheduled minutes are sent to the model, and its reply is accepted only if it matches an existing valid session or an approved action. The model cannot change tasks, deadlines, storage or the plan. If Ollama is unavailable the API returns HTTP 503 and planning continues unchanged (requirement 2.3.4).
- It is built on the earlier v2 walking skeleton, so it does **not** include the final build's What-if planner, dated commitments or newer UI. It has not been merged into the final product.

## Run it (macOS)

Requires Python 3.13, Google Chrome and [Ollama](https://ollama.com/download).

```bash
cd extensions/llm-advice
ollama pull qwen2.5:1.5b-instruct
python3 server.py                 # then open http://127.0.0.1:8000/
```

`STUDYFLOW_PORT=8001 python3 server.py` if port 8000 is busy. The full automated live acceptance run is `bash Run_Acceptance.command`; step-by-step manual checks are in [INTEGRATION_SETUP.md](INTEGRATION_SETUP.md).

## Evidence

- `live_evidence/20261204_224927/` — 8 of 8 live checks passed on macOS 26.5.1 (arm64), Chrome 158, Ollama 0.40.20, qwen2.5:1.5b-instruct; screenshots 01–07 and `acceptance_results.json`. The browser was a fresh isolated context on a development Mac, not a physically separate clean machine.
- `fresh_clone_evidence/` — core checks and timeout tests re-run from a fresh clone of the packaged branch.
- `tests/` — `test_api.py` (loopback REST tests), `run_core_checks.js` (planner checks), `live_acceptance.py`, `timeout_acceptance.py`.

## Scope decision

Using a runtime LLM is outside the approved MVP scope (LMS, calendar and LLM are future external interfaces). [MODEL_RECONCILIATION.md](MODEL_RECONCILIATION.md) records how this prototype would be reconciled with the Innoslate model if the team and instructor approved it as an optional scope change.
