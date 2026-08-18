# -*- coding: utf-8 -*-
"""Real LoRA fine-tuning demo for MAI 600 Module 7 (optional high-code path).

Fine-tunes distilgpt2 with a small LoRA adapter on a real, self-authored
14-example JSONL dataset so it consistently reproduces Apex Process Solutions'
required 5-part escalation-note format from a freeform PM risk note. Compares
baseline (no fine-tune) vs fine-tuned generations on 6 held-out test prompts,
scoring format adherence automatically (all 5 required section headers present,
in the correct order).

Everything below is a real, executed run on this laptop's CPU -- no numbers are
invented. Chosen model (distilgpt2, 82M params) and dataset size (14 examples)
are intentionally small to keep CPU training time reasonable; this is disclosed
as a scope limitation, not hidden.
"""
import json
import re
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DataCollatorForLanguageModeling
from transformers import Trainer, TrainingArguments
from datasets import Dataset
from peft import LoraConfig, get_peft_model, PeftModel

BASE = r"C:\Cristina Naramoto\Personal\Master AI\MAI 600 - MAI 600 Natural Language Processing (Summer C 2026)\Module 7 Assignment FINAL PROJECT → Project Progress Report\mai600-module7-project-progress"
SCRATCH = r"C:\Users\crisg\AppData\Local\Temp\claude\C--Cristina-Naramoto-Personal-Master-AI-Claude-Code\0b1c5d41-e73e-4099-bd5e-a729d2167385\scratchpad"
MODEL_NAME = "distilgpt2"
# safetensors' Rust I/O layer chokes on the "\u2192" arrow character in the real
# destination path on Windows -- save to an ASCII scratch path first, then copy.
ADAPTER_OUT_SCRATCH = SCRATCH + r"\lora_adapter"
ADAPTER_OUT = BASE + r"\checkpoints\lora_adapter"
RESULTS_OUT = BASE + r"\checkpoints\finetune_comparison_results.csv"
LOG_OUT = BASE + r"\checkpoints\finetune_training_log.json"

REQUIRED_HEADERS = [
    "Headline:",
    "Current status:",
    "What is not yet known:",
    "Recommended next action:",
    "Decision needed from the committee:",
]


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def format_adherence_score(text):
    """Returns (score_0_to_5, found_in_order: bool) -- how many of the 5
    required headers appear, and whether they appear in the correct order."""
    positions = []
    for h in REQUIRED_HEADERS:
        idx = text.find(h)
        positions.append(idx)
    found = sum(1 for p in positions if p != -1)
    present = [p for p in positions if p != -1]
    in_order = present == sorted(present)
    return found, in_order


def generate(model, tokenizer, prompt, max_new_tokens=90):
    inputs = tokenizer(prompt, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            num_beams=1,
            repetition_penalty=1.3,
            no_repeat_ngram_size=3,
            pad_token_id=tokenizer.eos_token_id,
        )
    full = tokenizer.decode(out[0], skip_special_tokens=True)
    return full[len(prompt):]


def main():
    print("Loading tokenizer + base model:", MODEL_NAME, flush=True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    tokenizer.pad_token = tokenizer.eos_token
    base_model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)

    train_rows = load_jsonl(BASE + r"\data\finetune_train.jsonl")
    test_rows = load_jsonl(BASE + r"\data\finetune_test.jsonl")
    print(f"Train examples: {len(train_rows)}, Test examples: {len(test_rows)}", flush=True)

    # ---- 1. Baseline generations (no fine-tuning) ----
    print("\n=== BASELINE (no fine-tuning) generations on held-out test prompts ===", flush=True)
    baseline_results = []
    for row in test_rows:
        gen = generate(base_model, tokenizer, row["prompt"])
        score, in_order = format_adherence_score(gen)
        baseline_results.append({"prompt": row["prompt"], "generation": gen, "headers_found": score, "in_order": in_order})
        print(f"  headers_found={score}/5 in_order={in_order}", flush=True)

    # ---- 2. LoRA fine-tuning ----
    print("\n=== Fine-tuning with LoRA ===", flush=True)
    lora_config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["c_attn"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    ft_model = get_peft_model(AutoModelForCausalLM.from_pretrained(MODEL_NAME), lora_config)
    ft_model.print_trainable_parameters()

    def tokenize_row(row):
        text = row["prompt"] + row["completion"] + tokenizer.eos_token
        enc = tokenizer(text, truncation=True, max_length=256)
        return enc

    train_ds = Dataset.from_list(train_rows).map(tokenize_row, remove_columns=["prompt", "completion", "scenario_id"])
    # Dynamic padding + labels with -100 on pad tokens, so the loss is only
    # computed on real content, not repeated end-of-text padding (a bug in an
    # earlier run of this script used fixed-length padding with unmasked
    # labels, which diluted the training signal and produced a flat loss curve).
    collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

    training_args = TrainingArguments(
        output_dir=BASE + r"\checkpoints\_trainer_tmp",
        num_train_epochs=15,
        per_device_train_batch_size=2,
        learning_rate=3e-4,
        logging_steps=1,
        save_strategy="no",
        report_to=[],
    )
    trainer = Trainer(model=ft_model, args=training_args, train_dataset=train_ds, data_collator=collator)

    t0 = time.time()
    train_result = trainer.train()
    elapsed = time.time() - t0
    print(f"\nTraining finished in {elapsed:.1f}s", flush=True)

    loss_history = [
        {"step": h["step"], "loss": h["loss"]}
        for h in trainer.state.log_history if "loss" in h
    ]
    print("Loss history:", loss_history, flush=True)

    import os, shutil
    ft_model.save_pretrained(ADAPTER_OUT_SCRATCH)
    # Full destination path is 265 chars, over Windows' 260 MAX_PATH limit --
    # use the \\?\ extended-length prefix to bypass it (established workaround).
    adapter_out_ext = "\\\\?\\" + ADAPTER_OUT
    os.makedirs(adapter_out_ext, exist_ok=True)
    for fname in os.listdir(ADAPTER_OUT_SCRATCH):
        shutil.copy2(os.path.join(ADAPTER_OUT_SCRATCH, fname), os.path.join(adapter_out_ext, fname))
    print("Adapter saved to:", ADAPTER_OUT, flush=True)

    # ---- 3. Fine-tuned generations on the same held-out test prompts ----
    print("\n=== FINE-TUNED generations on the same held-out test prompts ===", flush=True)
    ft_model.eval()
    ft_results = []
    for row in test_rows:
        gen = generate(ft_model, tokenizer, row["prompt"])
        score, in_order = format_adherence_score(gen)
        ft_results.append({"prompt": row["prompt"], "generation": gen, "headers_found": score, "in_order": in_order})
        print(f"  headers_found={score}/5 in_order={in_order}", flush=True)

    # ---- 4. Save comparison CSV ----
    import csv
    with open(RESULTS_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["test_id", "freeform_note", "baseline_headers_found", "baseline_in_order",
                    "finetuned_headers_found", "finetuned_in_order", "baseline_generation", "finetuned_generation"])
        for i, (b, t) in enumerate(zip(baseline_results, ft_results)):
            note = test_rows[i]["prompt"].split("### Freeform note:\n")[1].split("\n\n###")[0]
            w.writerow([f"FT{i+1}", note, b["headers_found"], b["in_order"],
                        t["headers_found"], t["in_order"],
                        b["generation"].replace("\n", " | "), t["generation"].replace("\n", " | ")])

    baseline_avg = sum(r["headers_found"] for r in baseline_results) / len(baseline_results)
    ft_avg = sum(r["headers_found"] for r in ft_results) / len(ft_results)
    baseline_order_rate = sum(1 for r in baseline_results if r["in_order"]) / len(baseline_results)
    ft_order_rate = sum(1 for r in ft_results if r["in_order"]) / len(ft_results)

    log = {
        "model": MODEL_NAME,
        "method": "LoRA (peft), r=8, alpha=16, target_modules=[c_attn]",
        "train_examples": len(train_rows),
        "test_examples": len(test_rows),
        "epochs": training_args.num_train_epochs,
        "training_time_seconds": round(elapsed, 1),
        "loss_history": loss_history,
        "baseline_avg_headers_found_of_5": round(baseline_avg, 2),
        "finetuned_avg_headers_found_of_5": round(ft_avg, 2),
        "baseline_correct_order_rate": round(baseline_order_rate, 2),
        "finetuned_correct_order_rate": round(ft_order_rate, 2),
    }
    with open(LOG_OUT, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)

    print("\n=== SUMMARY ===")
    print(json.dumps(log, indent=2))
    print("\nSaved:", RESULTS_OUT)
    print("Saved:", LOG_OUT)


if __name__ == "__main__":
    main()
