# Model Inference & Verification

How signatures become embeddings and embeddings become decisions. Covers
[app/model.py](../../app/model.py), [app/preprocess.py](../../app/preprocess.py),
[app/embedding.py](../../app/embedding.py), [app/similarity.py](../../app/similarity.py),
and [app/forgery/pipeline.py](../../app/forgery/pipeline.py).

## Models & loading

- Architecture: `SigNet` from `sigver.featurelearning.models` (2048-dim feature space).
- Bundled checkpoints (relative paths, cwd-dependent — run from repo root):
  - `models/signet.pth` — default model, loaded at import time in `app/model.py`.
  - `models/signet_f_lambda_0.95.pth` — forgery-aware SigNet-F, `SIGNET_F_PATH`.
- Checkpoints are tuples `(state_dict, classification_layer, forg_layer)`. Take `[0]`
  for the state dict. `load_model()` already handles tuple/list vs bare dict.
- Always `.to(DEVICE).eval()`. `DEVICE` is hardcoded to CPU.
- Loaded models are cached in `_loaded_models` by path — reuse `load_model()` /
  `load_default_signet_f()`; do NOT re-`torch.load` the same checkpoint.

## Preprocessing (must match training)

- `preprocess_from_bytes` reads grayscale via skimage, runs
  `sigver.preprocessing.preprocess_signature` with `CANVAS_SIZE = (952, 1360)`,
  reshapes to `(1, 1, 150, 220)`, and divides by 255.0.
- The `[0,1]` pixel range via `.div(255.0)` is REQUIRED — pretrained weights assume it.
- The input crop is `150x220`; preprocessing resizes to `170x242` then center-crops.
- `preprocess_from_bytes` returns a LIST of tensors (`[tensor]`) to allow multi-crop
  later; downstream code iterates the list. Preserve this list contract.

## Embeddings & similarity

- `extract_embedding` runs the model under `torch.no_grad()` and L2-normalizes
  (`F.normalize(p=2, dim=1)`). Pass `model_override` to use SigNet-F.
- Similarity is COSINE (higher = more similar), clamped to `[-0.9999, 0.9999]`.
  The codebase moved from distance to cosine — never reintroduce distance metrics.
- A reference prototype is the L2-normalized mean of reference embeddings (centroid).
- Aggregate with `statistics.median` across crops/references (not mean) — matches
  existing per-reference and centroid similarity computation.

## Decision thresholds (in app/similarity.py)

- `centroid_similarity >= 0.90 and min_ref >= 0.72` → `MATCH` / `high`
- else `centroid_similarity >= 0.83` → `POTENTIAL_FORGERY` / `might_be_forgery`
- else → `NO_MATCH` / `high`
- `match_percentage = int(similarity * 100)`, clamped 0–100.

## Two-stage pipeline

1. Run SigNet stage. If `NO_MATCH`, short-circuit and return (stage 2 not run).
2. Otherwise load SigNet-F; if available, re-run as stage 2. `final_decision` = stage2.
3. If SigNet-F can't load, fall back to stage1 with an explanatory `note`.

## Hard rules

- ALWAYS reuse cached models via `load_model`/`load_default_signet_f`; NEVER reload.
- ALWAYS preprocess through `preprocess_from_bytes` and keep the `.div(255.0)` step.
- ALWAYS use cosine similarity and `statistics.median` aggregation.
- NEVER hardcode new thresholds inline elsewhere — decision logic lives ONLY in
  `decide_from_similarities`. If thresholds must change, change them there.
- NEVER assume GPU; the app is CPU-only by design.
- NEVER change the `(1,1,150,220)` input shape or `CANVAS_SIZE` without retraining —
  they must match the pretrained models.
