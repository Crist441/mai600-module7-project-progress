# AI Usage Disclosure

**Student:** Cristina Naramoto · MAI 600 Module 7 (Summer "C" 2026)

## AI Tools Used

- [ ] ChatGPT
- [ ] Claude
- [ ] Gemini
- [ ] GitHub Copilot
- [x] Claude Code
- [x] Hugging Face (`transformers`, `peft`, `datasets` — real local LoRA fine-tuning run on `distilgpt2`)
- [x] Ollama (`nomic-embed-text` for embeddings, `llama3.2:3b` for generation — real, executed local calls, not planned/simulated)
- [ ] LM Studio
- [ ] Other: ___________

## How I Used AI

Claude Code organized this repository, wrote the retrieval/chunking/embedding/generation scripts,
reorganized real data already produced for the Module 6 proposal into the Module 7 required
structure, regenerated a full rank-1/2/3 retrieval log for all 6 test questions, built the
evaluation chart, and drafted `progress_report.md`, `methodology_draft.md`, and
`preliminary_results.md`. No new fabricated numbers were introduced during this reorganization —
every metric in this repository traces back to a real Ollama call.

Claude Code also wrote and ran the optional LoRA fine-tuning experiment (`gen_finetune_dataset.py`,
`run_lora_finetune.py`): generated the 20 self-authored training/test examples, wrote the LoRA
training loop with `peft`, executed the real training run (105 steps, 177.3s, loss 4.61 → 3.40 on
`distilgpt2`), and scored the resulting generations. A real bug was found in the first training
attempt (loss computed over padding tokens, producing a flat, non-informative loss curve) and fixed
before the reported run.

## Prompts Used

The 6 test questions in `data/test_cases.csv` — one per knowledge-base document — were reused
directly from the Module 6 repository's retrieval evaluation, where they were originally written to
give each question a real, matched, verifiable expected source document. The RAG prompt template
(instructing the model to answer only from retrieved context and cite its source) is the same one
used and saved in the Module 6 repository's `results/rag_demo_results.md`.

## What I Verified Myself

- I confirmed the 6 test questions and their expected source documents are the same real mapping
  used in the Module 6 repository (`results/retrieval_hit_rate_evaluation.csv`), not re-invented.
- I recomputed the full rank-1/2/3 retrieval log for this repository (`results/retrieved_chunks.csv`)
  directly from the cached real embeddings, rather than reusing only the top-1 result.
- I read all 6 real generated answers again before writing `preliminary_results.md`, to confirm the
  strengths/weaknesses described match what the model actually produced.
- I checked that the summary metrics in `results/summary_metrics.json` (100% retrieval hit rate,
  4.83 average groundedness, etc.) were computed by the script from the real per-question data, not
  typed in by hand.

## Failures or Limitations

- This progress report's 6-question test set only covers single-document questions, which is why
  it scores so well (100% retrieval hit rate). A harder, compound question (needing two documents
  at once) was tested separately in the Module 6 repository and genuinely failed at top-2
  retrieval — that failure is disclosed in `progress_report.md` and `preliminary_results.md` rather
  than omitted just because it did not fit this report's own test set.
- A follow-up attempt to fix that compound-question failure with a wider top-4 retrieval window
  timed out three times (up to 600 seconds) on this CPU-only laptop and is reported as an
  unresolved limitation, not silently dropped or replaced with an estimate.
- The LoRA fine-tuning experiment did not achieve its target: neither the baseline nor the
  fine-tuned model reproduced the exact required 5-header escalation-note format on any of the 6
  held-out test prompts (0.0/5 for both), even though training genuinely converged (loss
  4.61 → 3.40) and topical relevance clearly improved (1.83/5 → 3.33/5, hand-scored). This is
  reported as a real negative result — `checkpoints/adapter_or_checkpoint_notes.md` explains why
  RAG remains the better fit and what would need to change (more training data) for fine-tuning to
  close that gap.

## Academic Integrity Statement

I confirm that AI was used as a learning and support tool, not as a replacement for my own work.
