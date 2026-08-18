# -*- coding: utf-8 -*-
"""Generate a real, self-authored JSONL dataset for the Module 7 LoRA fine-tuning
demo: freeform PM risk/issue notes -> Apex Process Solutions' required 5-part
escalation-note format (see data/sample_documents/06_pmo_escalation_communication_guide.md).
"""
import json
import random

random.seed(42)

# Each scenario: (freeform_note, headline, current_status, not_yet_known, next_action, decision_needed)
# A second, differently-worded freeform_note per scenario is added below by
# FREEFORM_VARIANTS to give the tiny model more phrasing diversity to learn
# from without inventing new underlying scenarios.
FREEFORM_VARIANTS = {
    0: "reporting API vendor missed the deadline again, this is the third time this month and it's blocking the dev team",
    1: "the client added five more features that weren't in the SOW, scope is creeping fast",
    2: "we've burned through 85% of the budget and there's still two months of work left",
    3: "lost both senior devs on the payments module this week, no one else knows that code",
    4: "staging keeps failing on the legacy billing integration, root cause still unclear",
    5: "client IT still hasn't given us server access after three weeks, deployment is stuck",
    6: "QA just found 4 critical bugs two days before release, not sure we can still ship",
    7: "someone on the team thinks a subcontractor is breaching the data handling agreement",
    8: "the steering committee can't agree on priorities and it's blocking decisions for two weeks now",
    9: "cloud bill came in 40% over what we budgeted for hosting this month",
}

SCENARIOS = [
    (
        "vendor for the reporting API is late again, third time this month, devs are blocked",
        "Third-party reporting API vendor delay is now blocking the analytics workstream.",
        "The vendor has missed its delivery commitment for the reporting API three times this month; the analytics development team cannot proceed with integration testing.",
        "Whether the vendor's delay is a one-off resourcing issue on their side or a sign of a deeper capacity problem for the rest of the contract.",
        "Schedule a call with the vendor's account manager this week to get a firm, written delivery date and escalate internally if it slips again.",
        "None at this time — for awareness only.",
    ),
    (
        "client keeps adding new requirements every week, scope is way bigger than what we signed",
        "Uncontrolled scope growth from the client is exceeding the original signed statement of work.",
        "The client has requested five new features since kickoff that were not part of the original signed scope; the team has been absorbing them without a formal change request.",
        "Whether the client is aware these additions are outside the original scope, or believes they were always included.",
        "Pause informal scope additions and require all new requests to go through the formal change-request process before any further work is committed.",
        "Yes — approval to formally reject undocumented scope additions until a change request is signed.",
    ),
    (
        "budget is almost gone and we still have 2 months left on the project",
        "Project budget is on track to be exhausted roughly two months before the planned end date.",
        "Approximately 85% of the approved budget has been spent with two months of planned work remaining, based on the latest finance reconciliation.",
        "Whether the overrun is driven by the vendor delays already reported, by underestimated original scope, or both — root cause has not been isolated yet.",
        "Complete a full cost-to-complete reforecast with finance by end of week and identify which cost driver is largest.",
        "Yes — decision on whether to request additional budget or reduce remaining scope.",
    ),
    (
        "two senior devs just quit, we have no backup for the payments module",
        "Loss of two senior developers has left the payments module without a backup owner.",
        "Two senior engineers who were the only people familiar with the payments module resigned this week, effective in two weeks.",
        "How much undocumented knowledge exists only in their heads versus what is captured in code comments and design docs.",
        "Run structured knowledge-transfer sessions with the departing engineers before their last day and assign a new owner immediately.",
        "Yes — approval to bring in a contractor to cover the payments module short-term if internal backfill is not possible in time.",
    ),
    (
        "the new integration with the legacy billing system keeps failing in staging, not sure why yet",
        "The legacy billing system integration is failing intermittently in staging with an unconfirmed root cause.",
        "The integration has failed in 6 of the last 10 staging test runs; the failure is intermittent and not yet reproduced on demand.",
        "Whether the failure is caused by a timing/race condition, a data format mismatch, or an issue on the legacy system's side.",
        "Assign a dedicated engineer to reproduce the failure reliably before attempting any fix, and log every failed run with full detail.",
        "None at this time — for awareness only.",
    ),
    (
        "client's IT team hasn't given us server access for 3 weeks, we cannot deploy anything",
        "Deployment is blocked because the client's IT team has not granted server access for three weeks.",
        "Access requests were submitted three weeks ago and followed up on twice; no environment has been provisioned and no blocker has been given a reason.",
        "Whether the delay is due to the client's internal approval process, a staffing gap on their side, or a lower-priority ranking of this request.",
        "Request a direct call with the client's IT lead this week to get a specific commitment date, and flag the schedule risk this creates.",
        "Yes — decision on whether to formally notify the client that the go-live date is now at risk due to this delay.",
    ),
    (
        "QA found a bunch of critical bugs right before the release, not sure if we can ship on time",
        "Multiple critical defects found during pre-release testing are putting the planned release date at risk.",
        "QA has logged 4 critical-severity defects in the past two days of regression testing; none have been fixed or verified yet.",
        "Whether all 4 defects can be fixed and verified within the remaining test window, or whether some require a design change.",
        "Triage all 4 defects with engineering today to size the fix effort and confirm whether the release date is still realistic.",
        "Yes — decision on whether to hold the release date or delay it if defects cannot be resolved in time.",
    ),
    (
        "one of our subcontractors might be in breach of the data handling agreement, someone flagged it",
        "A subcontractor may be handling project data in a way that breaches the signed data-handling agreement.",
        "A team member flagged that the subcontractor appears to be storing exported data outside the agreed environment; this has not yet been independently confirmed.",
        "Whether this is a confirmed breach or a misunderstanding of the agreement, and how much data, if any, was actually affected.",
        "Engage the compliance team immediately to independently verify the flagged behavior before taking any further action.",
        "Yes — decision on whether to suspend the subcontractor's data access while the review is underway.",
    ),
    (
        "stakeholders on the steering committee disagree about priorities and it's stalling decisions",
        "Disagreement among steering committee stakeholders is stalling time-sensitive project decisions.",
        "Two steering committee members have given conflicting direction on feature priority for the next release over the past two weeks, and no decision has been finalized.",
        "Whether this reflects a genuine business priority conflict or a communication gap between the two stakeholders.",
        "Request a short, dedicated alignment session with both stakeholders before the next planning cycle to resolve the conflict directly.",
        "Yes — decision on which stakeholder's priority takes precedence if alignment cannot be reached in the session.",
    ),
    (
        "cloud hosting costs are way higher than what we estimated at the start",
        "Actual cloud hosting costs are significantly exceeding the original project estimate.",
        "The latest cloud bill is roughly 40% above the original monthly estimate used in the project budget, based on the last two billing cycles.",
        "Whether the overrun is from higher-than-expected usage, inefficient resource configuration, or a pricing change from the provider.",
        "Have the infrastructure team run a cost breakdown by service this week to identify the largest driver before proposing a fix.",
        "None at this time — for awareness only.",
    ),
]


def build_dataset():
    rows = []
    for idx, scenario in enumerate(SCENARIOS):
        freeform, headline, status, unknown, action, decision = scenario
        completion = (
            f"Headline: {headline}\n"
            f"Current status: {status}\n"
            f"What is not yet known: {unknown}\n"
            f"Recommended next action: {action}\n"
            f"Decision needed from the committee: {decision}"
        )
        for note in (freeform, FREEFORM_VARIANTS[idx]):
            prompt = f"### Freeform note:\n{note}\n\n### Escalation note:\n"
            rows.append({"prompt": prompt, "completion": completion, "scenario_id": idx})
    return rows


if __name__ == "__main__":
    rows = build_dataset()
    # Split by scenario_id (not by row) so both phrasing variants of a held-out
    # scenario go to the SAME split -- otherwise the model could see one
    # phrasing of a scenario in training and be "tested" on a near-duplicate.
    scenario_ids = list(range(len(SCENARIOS)))
    random.shuffle(scenario_ids)
    n_test_scenarios = 3
    test_ids = set(scenario_ids[:n_test_scenarios])
    train_rows = [r for r in rows if r["scenario_id"] not in test_ids]
    test_rows = [r for r in rows if r["scenario_id"] in test_ids]
    random.shuffle(train_rows)

    out_dir = r"C:\Cristina Naramoto\Personal\Master AI\MAI 600 - MAI 600 Natural Language Processing (Summer C 2026)\Module 7 Assignment FINAL PROJECT → Project Progress Report\mai600-module7-project-progress\data"
    with open(out_dir + r"\finetune_train.jsonl", "w", encoding="utf-8") as f:
        for r in train_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(out_dir + r"\finetune_test.jsonl", "w", encoding="utf-8") as f:
        for r in test_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"train: {len(train_rows)} rows, test: {len(test_rows)} rows")
    print("saved to:", out_dir)
