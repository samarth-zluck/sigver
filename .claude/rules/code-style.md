# Code Style

Conventions extracted from `app/` and `sigver/`. Match the existing style.

## Language & typing

- Python 3.11. Use modern built-in generics: `list[float]`, `dict[str, SigNet]`,
  `SigNet | None` — as in [app/model.py](../../app/model.py) and
  [app/similarity.py](../../app/similarity.py). Do NOT import `List`/`Dict`/`Optional`
  from `typing` in `app/` (the older `sigver/` library still uses `typing` — leave it).
- Type-annotate function signatures, especially public ones. Annotate return types
  (`-> torch.Tensor`, `-> dict`, `-> SigNet | None`).

## Functions & structure

- Prefer small, single-purpose functions. The pipeline is decomposed into
  `signet_stage` / `signetf_stage` / `staged_verify_pipeline` rather than one large
  function — follow that decomposition pattern when adding stages.
- Keep the FastAPI route thin: parse request, delegate to a pipeline function, return
  its dict. Business logic lives in `app/forgery/` and the `app/*.py` helpers, never in
  the route handler.

## Docstrings

- Use a module/function docstring describing behavior. `app/` uses concise prose
  docstrings; `sigver/` uses numpy-style (`Parameters`/`Returns`). When editing a file,
  match that file's existing docstring style.

## Async

- `async def` is used ONLY for FastAPI route handlers that `await ref.read()` on
  uploads (see [app/main.py](../../app/main.py)). All inference/preprocessing/decision
  code is synchronous, CPU-bound, plain functions. Do NOT make helper functions `async`.

## Imports

- Heavy or path-dependent imports (e.g. `from app.forgery import ...`) may be done
  inside the route function, as in `main.py`, to keep import-time work scoped.

## Hard rules

- ALWAYS keep route handlers thin and delegate to pipeline functions.
- ALWAYS use built-in generic types in `app/`; NEVER add `typing.List`/`Optional` there.
- NEVER put inference or decision logic directly in a FastAPI handler.
- NEVER edit files under `sigver/` to fix app-layer concerns — wrap them from `app/`.
