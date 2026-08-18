# Preliminary Results Draft

The current prototype was tested on **6 real examples** — one question per document in the
6-document PM knowledge base — all run through a real, locally served Ollama pipeline (no
simulated numbers).

## Preliminary Results Table

| Test ID | Input Type | System Version | Output Summary | Metric Used | Score / Result | Observation |
|---|---|---|---|---|---|---|
| T1 (Q1) | Question | RAG prototype | Correctly defined RAID (Risks/Assumptions/Issues/Dependencies), correctly cited | Groundedness | 5/5 | Did not break down each letter individually as asked |
| T2 (Q2) | Question | RAG prototype | Complete, correct RACI breakdown, all 4 roles | Completeness | 5/5 | Best answer of the six |
| T3 (Q3) | Question | RAG prototype | Retrieved right document but gave a vague answer | Helpfulness | 2/5 | Correct retrieval did not guarantee a useful answer |
| T4 (Q4) | Question | RAG prototype | Correct, complete change-request reject conditions | Accuracy | 5/5 | Matches source closely |
| T5 (Q5) | Question | RAG prototype | All 3 escalation conditions reproduced in order | Completeness | 5/5 | Correctly cited |
| T6 (Q6) | Question | RAG prototype | All 5 escalation-note elements reproduced in order | Format adherence | 5/5 | Correctly cited |

Full data: `results/evaluation_scores.csv`, `results/generated_outputs.csv`.

## Summary Metrics (real, computed from the 6 tests)

| Metric | Result |
|---|---|
| Number of test cases | 6 |
| Retrieval hit rate (top-3) | 100% |
| Top-1 source match rate | 100% |
| Citation match rate | 100% |
| Average groundedness | 4.83 / 5 |
| Average format adherence | 5.0 / 5 |
| Average completeness | 4.0 / 5 |
| Average helpfulness | 4.33 / 5 |
| Average accuracy | 4.67 / 5 |
| Average response time | 29.0 seconds |

## Early Strengths

Retrieval is reliable when a question maps cleanly to one document: 100% hit rate across all 6
knowledge-base documents. Generation is well-grounded (4.83/5 average) and format adherence is
perfect (every answer included the required citation line). This directly answers the Module 5
failure this project set out to fix: the RAID/RACI-style domain questions that scored 1/5 with no
retrieval now score 5/5 and 5/5 respectively when the correct document is retrieved and given to
the model.

## Early Weaknesses

Completeness is the weakest score (4.0/5): one answer (risk-prioritization, Q3/T3) retrieved the
correct source but gave a vague, circular answer rather than stating the actual decision rule —
evidence that groundedness and helpfulness are not the same thing. Separately, an earlier
proof-of-concept test (in the Module 6 repository) found that a **compound** question needing two
documents at once broke retrieval at top-2 (it returned 2 chunks from the wrong single document);
a follow-up test at top-4 to fix this timed out three times on CPU-only hardware and is reported as
unresolved. Response time (29s average) is workable for drafting but too slow for live chat use.

## Comparison to Baseline

The baseline is the Module 5 no-retrieval benchmark of the same model on a domain-terminology
question: **1/5 Accuracy, 1/5 Grounding**. With retrieval, the equivalent domain questions in this
report scored **5/5 Accuracy on the RAID question (T1)** and **5/5 Completeness on the RACI question
(T2)** — a clear, measured improvement on exactly the failure mode the Module 6 proposal identified,
though on a different, easier (single-document) framing of the question than the original Module 5
prompt used.

## Next Improvements

The most important issue to fix before the final submission is the compound-question retrieval
failure: widen the knowledge base past 6 documents, test whether a larger top-k (tuned to stay
within a reasonable generation time on CPU-only hardware) recovers the missed RAID chunk, and add
more test questions that deliberately span two documents rather than only single-document questions.

## Fine-Tuning Experiment Results (Optional High-Code Addition)

A real LoRA fine-tuning experiment (`distilgpt2` + `peft`) was run to directly test whether
fine-tuning would help this project's format-consistency problem more than RAG already does. Real
training: loss 4.61 → 3.40 over 105 steps, 177.3s CPU-only.

| Metric (6 held-out test prompts) | Baseline (no fine-tune) | Fine-tuned |
|---|---|---|
| Exact required-header format reproduced | 0.0/5 | 0.0/5 |
| Topical relevance (hand-scored 1–5) | 1.83/5 | 3.33/5 |

**Strength found:** fine-tuning genuinely improved how well the model's answers matched the specific
situation described in a new input (from generic boilerplate to on-topic content), and reduced at
least one observed hallucination (an invented "$1 million" compensation figure appeared only in a
baseline generation, not the fine-tuned one on the same prompt).

**Weakness found:** with only 14 training examples, neither model learned to reproduce the exact
required 5-header format — real evidence that this fine-tuning attempt needs substantially more
data to reach the format reliability RAG already achieves (5.0/5) with no training at all. Full
comparison: `results/rag_vs_finetuning_decision.csv`; full detail:
`checkpoints/adapter_or_checkpoint_notes.md`.
