# Research Library (sigver/)

`sigver/` is the upstream academic codebase (Hafemann et al., re-implemented in
PyTorch). The product `app/` depends on it for the `SigNet` architecture and
preprocessing. Touch it only when doing training/research work, not app features.

## Layout

- `sigver/featurelearning/` — train the writer-independent CNN feature extractor
  (SigNet / SigNet-F). Models in `sigver/featurelearning/models/signet.py`.
- `sigver/wd/` — writer-dependent classifiers: train + evaluate (FRR, FAR, EER, AUC).
- `sigver/metalearning/` — MAML-based fast adaptation to new users.
- `sigver/adversarial/` — adversarial example training/defenses (Madry, EnsAdv, PGD).
- `sigver/datasets/` — dataset adapters: `gpds`, `cedar`, `mcyt`, `brazilian`.
- `sigver/preprocessing/` — `normalize.py`, `crop.py`, `process_dataset.py`.

## Data contract

Training data is a single `.npz` file with:
- `x`: images, `N x 1 x H x W`
- `y`: writer id per signature, `N`
- `yforg`: forgery flag (1 = forgery, 0 = genuine), `N`

Generate it with `python -m sigver.preprocessing.process_dataset` (removes background
via OTSU, centers in canvas, resizes to 170x242).

## Available model architectures

`available_models` in `sigver/featurelearning/models/__init__.py`:
`signet` (2048-dim), `signet_thin` (1024-dim), `signet_smaller`. The app uses `signet`.

## Hard rules

- Pretrained weights assume pixels in `[0,1]` — always `.div(255)` before the model.
- SigNet-F = SigNet trained with `--forg --lamb 0.95` (forgery-aware). Same architecture.
- NEVER alter the `(x, y, yforg)` npz contract — every dataset adapter and training
  script depends on it.
- NEVER change `SigNet` layer dimensions; bundled `models/*.pth` weights are tied to
  the exact architecture in `signet.py`.
- Prefer running these modules as `python -m sigver.<module>` (they are CLI entry
  points with argparse), not by importing ad hoc.
