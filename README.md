# MAI 600 — Module 7: Final Project Progress Report

**Project:** Local RAG-Grounded PMO Risk Assistant
**Student:** Cristina Naramoto · Atlantis University · MAI 600 Natural Language Processing (Summer "C" 2026)
**Domain:** Project management / PMO risk governance — fictional company Apex Process Solutions
**Related repositories:**
[Module 5 — Local Model Bake-off](https://github.com/Crist441/mai600-module5-local-model-bakeoff) ·
[Module 6 — Final Project Proposal](https://github.com/Crist441/mai600-final-project-proposal)

---

## Project Purpose

This repository is the Module 7 working-prototype milestone: it demonstrates that the SLM + RAG
system proposed in Module 6 actually runs end-to-end, on real local infrastructure, and produces
evaluable output — not just a plan.

## Current Prototype

A real, locally served Ollama pipeline (`nomic-embed-text` for embeddings, `llama3.2:3b` for
generation) retrieves relevant passages from a 6-document PM knowledge base and generates cited
answers. It was tested on 6 real questions (one per document): **100% retrieval hit rate**, **100%
citation match**, and an average hand-scored quality of 4.83/5 Groundedness and 5.0/5 Format
adherence. Full details in `progress_report.md`, `methodology_draft.md`, and
`preliminary_results.md`.

**This is not a Colab-only demo.** Every number in this repository comes from a real Ollama call on
the student's own laptop — see `progress_report.md` Section 3 (Local Serving Check).

## Folder Structure

```
mai600-module7-project-progress/
├── README.md
├── progress_report.md
├── methodology_draft.md
├── preliminary_results.md
├── ai_usage_disclosure.md
│
├── data/
│   ├── test_cases.csv              # 6 real test questions, one per knowledge-base document
│   └── sample_documents/           # the 6 PM knowledge-base documents (from Module 6)
│
├── notebooks/
│   └── module7_project_progress_colab.ipynb   # real code + real captured outputs
│
├── results/
│   ├── retrieved_chunks.csv        # rank 1-3 retrieval log for all 6 questions (18 rows)
│   ├── generated_outputs.csv       # real Ollama-generated, cited answers
│   ├── evaluation_scores.csv       # automated + hand-scored metrics per question
│   ├── benchmark_results.csv       # real response times per question
│   └── summary_metrics.json        # aggregated real numbers
│
├── images/
│   ├── pipeline_diagram.png        # SLM + RAG architecture
│   └── evaluation_chart.png        # retrieval metrics + quality scores, real data
│
└── checkpoints/
    └── adapter_or_checkpoint_notes.md   # explains why fine-tuning was not attempted this milestone
```

## Preliminary Metrics

See `results/summary_metrics.json` and `results/evaluation_scores.csv`. Headline numbers: 100%
retrieval hit rate (top-3), 100% citation match, 4.83/5 average groundedness, across 6 real test
questions.

## Draft Article Sections

- `methodology_draft.md`
- `preliminary_results.md`

## AI Usage Disclosure

See `ai_usage_disclosure.md`.

## Local Serving Check

See `progress_report.md` Section 3 — Ollama served both models locally on the student's own laptop,
not in a Colab VM.
