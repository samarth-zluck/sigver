# API Conventions

The verification service is a FastAPI app in [app/main.py](../../app/main.py).
Endpoints accept signature images and return a structured verdict.

## Endpoint shape

- Current endpoint: `POST /staged_verify`.
- Inputs are multipart file uploads, not JSON:
  - `references: List[UploadFile] = File(...)` — one or more genuine samples
  - `test: UploadFile = File(...)` — the signature to check
- Read upload bytes with `await ref.read()` in the handler, then pass raw `bytes`
  into the pipeline. Pipelines operate on `bytes`, never on `UploadFile`.

## Response contract

Responses are plain dicts (FastAPI serializes to JSON). The canonical shape from
[app/forgery/pipeline.py](../../app/forgery/pipeline.py):

```
{
  "final_decision": "MATCH" | "POTENTIAL_FORGERY" | "NO_MATCH",
  "stages": {
    "stage1": { ...stage result... },
    "stage2": { ...stage result... }   # present only if stage 2 ran
  },
  "note": "..."   # present when a stage was skipped
}
```

Each stage result contains exactly these keys: `decision`, `confidence`,
`match_percentage`, `centroid_similarity`, `min_reference_similarity`,
`reference_similarities` (stage 2 also adds `model_path`).

## Decision vocabulary (fixed contract)

- `decision`: `MATCH` | `POTENTIAL_FORGERY` | `NO_MATCH` — never add or rename.
- `confidence`: `high` | `might_be_forgery` (as produced by
  `decide_from_similarities`). Keep these literal strings.
- `match_percentage`: integer 0–100.

## Hard rules

- ALWAYS return the full stages structure; expose both stage1 and stage2 when stage 2 runs.
- ALWAYS keep `final_decision` = stage2's decision when stage 2 ran, else stage1's.
- When a stage is skipped, ALWAYS include a human-readable `note` explaining why
  (matches existing behavior for NO_MATCH short-circuit and missing SigNet-F).
- NEVER change the decision/confidence string literals — they are the public contract
  and must match PRODUCT_OVERVIEW.md.
- NEVER accept JSON bodies for images; use multipart `UploadFile` uploads.
- New endpoints belong in `app/main.py` as thin handlers delegating to `app/forgery/`
  or new `app/` pipeline modules.
