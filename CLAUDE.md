# CLAUDE.md

## What This Is

Sigver is an offline handwritten signature verification system. Given a few genuine
reference signatures and one signature to check (images — scans/photos, not live
pen capture), it returns a decision (`MATCH` / `POTENTIAL_FORGERY` / `NO_MATCH`),
a match percentage, and a confidence level. A two-stage check runs a general SigNet
model first, then a forgery-aware SigNet-F model on suspicious cases.

## Stack

- Python 3.11 (`.venv/` is the active environment)
- FastAPI + Uvicorn — the verification web service (`app/`)
- PyTorch (CPU) — SigNet CNN feature extractor, loaded from `models/*.pth`
- scikit-image — image preprocessing (OTSU background removal, centering, resize)
- numpy, scikit-learn — research library numerics and WD classifiers

## Key Commands

- `uvicorn app.main:app --reload` — run the verification API (MUST run from repo root)
- `fastapi dev app/main.py` — same, with FastAPI dev server
- `python -m sigver.preprocessing.process_dataset --dataset <name> --path <in> --save-path <out.npz>` — preprocess a dataset
- `python -m sigver.featurelearning.train --model signet --dataset-path <data.npz> --logdir <dir>` — train SigNet feature extractor (add `--forg --lamb 0.95` for SigNet-F)
- `python -m sigver.wd.test -m signet --model-path <pth> --data-path <npz> --save-path <out>` — train/evaluate writer-dependent classifiers
- `python -m sigver.metalearning.train --dataset-path <npz> --logdir <dir>` — train meta-learner

## Folder Map

- `app/` — FastAPI verification service (the deployable application)
- `app/forgery/` — two-stage verification pipeline orchestration
- `sigver/` — academic research library (training, eval, datasets, adversarial)
- `models/` — bundled pretrained checkpoints (`signet.pth`, `signet_f_lambda_0.95.pth`)
- `specs/` — spec-driven development specs (WORKFLOW.md, TEMPLATE.md, feature specs)
- `docs/` — currently empty
- `.claude/rules/` — coding rules Claude must follow (see below)
- `.claude/skills/` — SDD slash commands

## Naming Rules

- The product is branded "Sigver"; the `sigver/` package is the upstream academic
  code (Hafemann et al.). New product code lives in `app/`, NOT in `sigver/` — treat
  `sigver/` as a vendored research dependency.
- Decision vocabulary is fixed: `MATCH`, `POTENTIAL_FORGERY`, `NO_MATCH`. Never invent
  new labels — these strings are the API contract and match the product overview.

## Undocumented Architecture

- Model paths are hardcoded as RELATIVE paths (`models/signet.pth`) in
  [app/model.py](app/model.py), and `models/signet.pth` is loaded at IMPORT time. The
  app only works when launched from the repo root; importing from elsewhere crashes.
- Decision thresholds (cosine 0.90 / 0.83 / 0.72) are hardcoded magic numbers in
  [app/similarity.py](app/similarity.py). These are the entire accept/review/reject logic.
- Checkpoints are tuples `(state_dict, classification_layer, forg_layer)`, not bare
  state dicts — unpack `[0]` when loading.
- Pretrained models expect pixels in `[0,1]`: always `.div(255.0)` after preprocessing.
- Stage 2 (SigNet-F) only runs when Stage 1 is not `NO_MATCH`; if stage1 rejects, the
  system short-circuits. Final decision = stage2 when run, else stage1.
- `requirements.txt` is INCOMPLETE — it omits `fastapi`, `uvicorn`, and
  `python-multipart` even though the app needs them (they exist only in `.venv/`).

## Rules

Follow the coding rules in [.claude/rules/](.claude/rules/). Feature specs live in
[specs/](specs/) — read the relevant spec before implementing a feature.

## Session Startup

At the start of EVERY session: read this CLAUDE.md, read [specs/WORKFLOW.md](specs/WORKFLOW.md),
then run `ls specs/` to index spec filenames only (do NOT read their contents). Then wait
for a task. Only read a specific spec file when a relevant task comes in.

Available SDD commands:
- `/sdd-audit` — read and report on a module, touch nothing
- `/sdd-spec` — create a new spec for a new feature
- `/sdd-change` — update an existing spec when requirements change
- `/sdd-implement` — implement an approved spec
