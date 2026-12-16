# Proposed Innoslate and team reconciliation — not applied

The original SPEC excludes runtime LLM assistance; D-09 defers F.4–F.6. This candidate is an optional scope-change proposal, not a retroactive rewrite of the approved model. Team and instructor approval are required before treating it as the release.

In Innoslate Database, find existing entities, append implementation status notes (do not delete or replace requirement text), and save/retain screenshots after approval. Proposed notes:
- Academic/LMS interface (D-09): Deferred; manual task entry remains the alternative.
- External Calendar interface (D-09, CR-8/CR-15): Deferred; manual availability and in-app plan remain the alternative.
- LLM-assisted advice (D-09, AI-01/AI-02): Optional candidate implements local REST-to-Ollama advisory selection. Test-double containment checks passed; live model and browser acceptance pending. Existing MVP works without model.
- 2.1.3 / CR-17 (D-06): Authenticated access not implemented; local workspace separation only.
- UC.3.11 Confirm Study Plan (D-01): Modified; saving inputs recalculates the plan.

Proposed new decision record: optional read-only advisory path, browser snapshot → REST API → local Ollama → allow-list validation → display. Reason: address general Chapter 13 rubric without transferring scheduling authority to LLM; use anonymous data only. Proposed requirement (not approved): advice shall match an existing valid session or a permitted review action, shall not modify any saved task, deadline or plan, and shall leave existing planning available when inference fails. Trace to AI-01/AI-02 and SR-09 scope control, preserve 2.3.4 external-service independence. Model owner must establish actual entity identifiers, function/asset/contract links, and test-case traceability; add proposed endpoint and advisory assets only after team approval. B/C owners should reconcile sequence, interface contract and evidence against the final release; A owner should add divergence records and traceability. No actual Innoslate modification or instructor waiver is claimed.

Release checklist: team selects final build; ports and model digest verified; review new code and licenses; live model advice + failure guardrails + clean browser demo recorded; reconcile model and all earlier sections; commit reviewed version and evidence to GitHub; update Part D results and submit Chapter 13.
