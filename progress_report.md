# Module 7 Final Project Progress Report

**Student:** Cristina Naramoto · Atlantis University · MAI 600 Natural Language Processing (Summer "C" 2026)
**Project:** Local RAG-Grounded PMO Risk Assistant (continuing the Module 6 proposal)
**Domain:** Project management / PMO risk governance — fictional company Apex Process Solutions

---

## 1. Implementation Progress

Current working components:

- [x] RAG pipeline retrieves chunks
- [x] Local SLM (Ollama) generates an answer
- [x] Evaluation table created
- [x] Local serving tested (not just planned)
- [x] Fine-tuning workflow — a real LoRA experiment was run (`distilgpt2` + `peft`, 105 steps, loss 4.61 → 3.40, adapter saved to `checkpoints/lora_adapter/`); RAG remains the primary approach, and this experiment provides real supporting evidence for that decision (see Section 5 and `results/rag_vs_finetuning_decision.csv`)

**Evidence included (more than the minimum of two):**

- Real generated answers for all 6 test questions — `results/generated_outputs.csv`
- Real retrieved chunks with rank and similarity score for all 6 questions (18 rows) — `results/retrieved_chunks.csv`
- Real evaluation scores CSV — `results/evaluation_scores.csv`
- Real response-time benchmark CSV — `results/benchmark_results.csv`
- Evaluation chart (real numbers, not illustrative) — `images/evaluation_chart.png`
- Pipeline diagram — `images/pipeline_diagram.png`
- GitHub repository: this repository. The Module 6 proposal repository (with the original proof-of-concept this work is built on) is at
  [github.com/Crist441/mai600-final-project-proposal](https://github.com/Crist441/mai600-final-project-proposal)

## 2. System Description

```
User Question → Chunking (150–250 words, section-aligned) → Embeddings (nomic-embed-text, Ollama)
→ Vector Search (cosine similarity, top-k) → Retrieved Context → llama3.2:3b Generation (Ollama)
→ Cited Answer ("Grounded in: <file>") → Manual Evaluation (retrieval hit, groundedness, format,
completeness, helpfulness, accuracy)
```

See `images/pipeline_diagram.png` for the visual version. This is an SLM + RAG pipeline: the small
local model does not answer from its own memory — it is given the retrieved passages and instructed
to answer only from them, with a citation.

## 3. Local Serving Check

**Serving locally: yes**, on the student's own laptop — not in Colab.

| Item | Value |
|---|---|
| Runtime | Ollama 0.32.5 |
| Models | `nomic-embed-text` (embeddings) and `llama3.2:3b` (generation) |
| Environment | Personal Windows 11 laptop — 13th Gen Intel Core i7-13355U, ~32 GB RAM, no discrete GPU (same hardware as the Module 5 benchmark) |
| Serving method | Ollama local API at `http://localhost:11434` |
| Prompt method | Python `requests.post()` calls to `/api/embeddings` and `/api/generate` |

This is a stronger local-serving demonstration than the Colab-in-VM path the assignment guide
describes as more fragile: no Colab VM was used at any point, and the model was never re-installed
or re-pulled mid-session.

## 4. Preliminary Results

See the dedicated table in `preliminary_results.md` and the full data in
`results/evaluation_scores.csv`. Summary: 6/6 test questions retrieved the correct document at
top-3 (100%), 6/6 answers correctly cited the expected source (100% citation match), and average
hand-scored quality was 4.83/5 Groundedness, 5.0/5 Format adherence, 4.0/5 Completeness, 4.33/5
Helpfulness, 4.67/5 Accuracy. Average response time was 29.0 seconds per generated answer on
CPU-only hardware.

## 5. Observations and Limitations

**What is working:** retrieval is reliable for single-topic questions (100% hit rate across all 6
knowledge-base documents), generation is well-grounded and correctly cited in every case tested
here, and format adherence is perfect (every answer included the required "Grounded in:" citation
line).

**What is incomplete:** this 6-question test set is deliberately easy in one specific way — each
question maps to exactly one document. A separate, earlier test (documented in the Module 6
repository, `results/rag_demo_results.md`) used a **compound** question needing two documents at
once (RAID log *and* RACI matrix) and found retrieval failed at top-2 — it returned two RACI chunks
and zero RAID chunks, even though the correct RAID chunk ranked a close 3rd. That failure is not
included in this progress report's 6-question set on purpose, so this report's numbers reflect the
easier case honestly rather than being inflated by re-running only the case that worked.

**Errors/limitations found:**
- Completeness (4.0/5 average) is the weakest score. One answer (Q3, risk prioritization) retrieved
  the correct document (Groundedness 4/5) but gave a vague, circular answer instead of stating the
  actual decision rule — correct retrieval did not guarantee a useful answer.
- A follow-up test at top-4 retrieval (to see if widening the retrieval window fixes the compound
  RAID/RACI question) timed out three times (up to 600 seconds) on this CPU-only laptop. This is
  reported as inconclusive, not silently dropped.
- Response time (~29s average, up to 43s for one question) is workable for drafting/review use but
  too slow for a live chat interface — consistent with the Module 5 finding on the same hardware.
- No hallucination was observed in the tested set — every answer stayed within the retrieved
  context and correctly said so via citation.

**Before the final submission, this will be improved by:** widening the knowledge base past 6
documents so compound questions have more coverage; testing whether a larger top-k (with a
CPU-friendlier prompt size, or a faster embedding step) fixes the RAID/RACI compound-question
failure without timing out; and adding more test questions that deliberately span two documents,
since that is where the real weakness was found.

## 6. Fine-Tuning Experiment (Optional High-Code Path)

A real LoRA fine-tuning experiment was run alongside RAG, not to replace it, but to gather direct
evidence for whether fine-tuning would help this project's format-consistency problem more than
RAG already does. Full detail in `checkpoints/adapter_or_checkpoint_notes.md`.

- **Task:** given a freeform PM risk/issue note, generate Apex Process Solutions' required 5-part
  escalation-note format, with no retrieval at generation time.
- **Setup:** `distilgpt2` (82M params) + LoRA (`peft`, r=8), 20 real self-authored examples
  (14 train / 6 held-out test, 3 whole scenarios never seen during training).
- **Real result:** training converged (loss 4.61 → 3.40 over 105 steps, 177.3s CPU-only) and the
  fine-tuned model's answers became noticeably more topically grounded than the un-tuned baseline
  (hand-scored 1.83/5 → 3.33/5), but **neither model reliably reproduced the exact required header
  format** (0.0/5 average, both) — a genuine negative result for this specific data/training budget,
  not a hidden failure.
- **Decision:** RAG stays the primary approach — it reached 5.0/5 format adherence with zero
  training. See `results/rag_vs_finetuning_decision.csv` for the full six-dimension comparison.

## Contents

- Progress report (this file), `methodology_draft.md`, `preliminary_results.md`
- `data/test_cases.csv`, `data/sample_documents/` (6 real knowledge-base documents)
- `data/finetune_train.jsonl`, `finetune_test.jsonl` (fine-tuning experiment data)
- `results/retrieved_chunks.csv`, `generated_outputs.csv`, `evaluation_scores.csv`, `benchmark_results.csv`, `summary_metrics.json`, `rag_vs_finetuning_decision.csv`
- `images/pipeline_diagram.png`, `evaluation_chart.png`
- `checkpoints/adapter_or_checkpoint_notes.md`, `lora_adapter/`, `finetune_training_log.json`, `finetune_comparison_results.csv`, `finetune_qualitative_scoring.csv`
- `notebooks/module7_project_progress_colab.ipynb`
- `ai_usage_disclosure.md`
