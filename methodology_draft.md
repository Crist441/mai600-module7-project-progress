# Methodology Draft

This project uses an **SLM + RAG** approach to solve a real, already-measured problem: Module 5
of this course found that a local language model (`llama3.2:3b`, via Ollama) gives a confident,
fluent, *wrong* answer when explaining PM terminology from its own memory (1/5 Accuracy and
Grounding on a RAID log question), while scoring perfectly (5/5) on tasks where the needed
information was already in the prompt. This project tests whether retrieval — giving the model the
correct definition to read instead of asking it to recall it — fixes that specific failure.

## Data Collection

The input data is a 6-document PM knowledge base (`data/sample_documents/`), purpose-written for
this project: three general project-management reference guides (RAID log, RACI matrix, risk
probability × impact prioritization — standard, real PM practice, not invented) and three fictional
Apex Process Solutions policy documents (change-request decision model, risk-management policy,
escalation guide), continuing the same fictional company used in Modules 4–6. No real client,
employer, or confidential information appears anywhere in the data.

## Preprocessing

Each document was split into chunks of roughly 150–250 words, aligned to `##` section boundaries so
a definition is never split mid-sentence across two chunks. This produced 28 chunks across the 6
documents. Each chunk was embedded with `nomic-embed-text` via Ollama's local `/api/embeddings`
endpoint.

## Prompting Strategy / RAG Pipeline

For each test question: the question is embedded with the same model; cosine similarity is computed
against all 28 chunk embeddings; the top-2 chunks are selected as context; a prompt instructs
`llama3.2:3b` to answer *only* from the retrieved passages and to add a line starting with
"Grounded in:" naming the source document. The full pipeline is:

```
User Question → Chunking → Embeddings → Vector Search → Retrieved Context
→ llama3.2:3b Generation → Cited Answer → Evaluation
```

## Local Model Serving

`llama3.2:3b` and `nomic-embed-text` were served locally through Ollama on the student's own
Windows laptop (13th Gen Intel Core i7-13355U, ~32 GB RAM, no GPU) — the same hardware used for the
Module 5 benchmark. No Colab VM was used for generation; every number in this report comes from a
real local Ollama call via Python `requests.post()`.

## Evaluation Method

The system was tested on 6 real test questions, one per knowledge-base document (`data/test_cases.csv`).
For each question, retrieval hit rate (top-3), top-1 source match, and citation match were computed
automatically; groundedness, format adherence, completeness, helpfulness, and accuracy were scored
by hand on a 1–5 scale after reading each real generated answer against its source passage
(`results/evaluation_scores.csv`). A separate, earlier proof-of-concept (documented in the Module 6
repository) tested a harder **compound** question spanning two documents at once and found a real
retrieval failure at top-2 — that result is discussed in `preliminary_results.md` and
`progress_report.md` rather than hidden, since it is the most informative failure found so far.

## Fine-Tuning Experiment (Optional High-Code Addition)

To gather direct evidence rather than rely only on reasoning, a real LoRA fine-tuning experiment was
also run this milestone, on a task RAG had not been asked to do: generating Apex Process Solutions'
required 5-part escalation-note format from a brand-new freeform risk note, with no retrieval at
generation time. Data: 20 real, self-authored (freeform note, structured escalation note) pairs
across 10 fictional PM scenarios (`data/finetune_train.jsonl`, `data/finetune_test.jsonl`, 3
scenarios held out entirely as test). Model: `distilgpt2` (82M params) with a LoRA adapter (`peft`,
r=8, alpha=16, target_modules=["c_attn"], 0.18% of parameters trainable). Training: 15 epochs, batch
size 2, learning rate 3e-4, 105 steps, 177.3 seconds on CPU-only hardware, loss 4.61 → 3.40 (a real,
correctly-converging curve — an earlier attempt with a label-masking bug produced a flat, uninformative
curve and was discarded, not reported). Evaluation: automatic exact-header-match scoring for format
adherence, plus hand-scored (1–5) topical relevance on the 6 held-out test prompts. Full detail:
`checkpoints/adapter_or_checkpoint_notes.md`.

## Why RAG and Not Fine-Tuning

Fine-tuning was considered (per the Module 6 proposal) but originally deprioritized for the RAG
milestone, because the identified problem is a **knowledge/grounding** gap, not a formatting or
style gap — the base model already reproduces required formats correctly (5/5 Format adherence in
this evaluation). To test that reasoning directly rather than just assert it, a real LoRA fine-tuning
experiment was also run this milestone (`distilgpt2` + `peft`, 20 self-authored examples, 105
training steps, loss 4.61 → 3.40). It genuinely improved topical grounding on new inputs (hand-scored
1.83/5 → 3.33/5) but did not learn to reproduce the exact required escalation-note format (0.0/5 for
both the baseline and fine-tuned model) — real evidence, not an assumption, that RAG addresses this
project's grounding/format problem more directly, more cheaply, and with far less data than this
fine-tuning attempt needed. Full detail: `checkpoints/adapter_or_checkpoint_notes.md` and
`results/rag_vs_finetuning_decision.csv`.
