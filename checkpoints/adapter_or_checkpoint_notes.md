# Fine-Tuning / Checkpoint Notes

No LoRA/QLoRA adapter or checkpoint was produced for this milestone. This folder exists to match
the suggested repository structure and to document that decision explicitly rather than leave it
unexplained.

## Why fine-tuning was not attempted this milestone

Per the Module 6 proposal (`references.md` / `proposal.md` Section 7), the problem this project
targets is a **grounding** gap, not a **format or style** gap: Module 5's benchmark already showed
`llama3.2:3b` reproduces required output formats correctly (5/5 on structured-output and
hallucination-avoidance tasks) — it fails specifically when the correct fact is not in front of it.
RAG addresses that directly. Fine-tuning would be the right tool if the problem were instead "the
model doesn't follow our house style/format consistently," which this evaluation's 5/5 average
Format adherence score shows is not the current bottleneck.

## When fine-tuning would become relevant

If, after widening the knowledge base and re-testing compound questions (the planned Week 8 next
step), retrieval and prompting alone cannot reliably fix answer *completeness* (currently the
weakest score at 4.0/5), fine-tuning on PMO-specific response patterns would become the next
candidate to test — see `results/rag_vs_finetuning_decision.csv`-style reasoning in
`methodology_draft.md`.
