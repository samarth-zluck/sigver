import torch
from sigver.featurelearning.models import SigNet

DEVICE = torch.device("cpu")

# default model (pretrained SigNet)
_state_dict, _, _ = torch.load(
    "models/signet.pth",
    map_location=DEVICE
)

model = SigNet().to(DEVICE).eval()
model.load_state_dict(_state_dict)

# cache for additional loaded models (e.g. SigNet-F)
_loaded_models: dict[str, SigNet] = {}


def load_model(checkpoint_path: str) -> SigNet:
    """Load a SigNet model from `checkpoint_path` and cache it.

    Expected checkpoint format is the same as used in this repo (state_dict, ...).
    Returns a model in eval() mode on `DEVICE`.
    """
    global _loaded_models
    if checkpoint_path in _loaded_models:
        return _loaded_models[checkpoint_path]

    state = torch.load(checkpoint_path, map_location=DEVICE)
    # checkpoint may contain (state_dict, ...) or just state_dict
    if isinstance(state, tuple) or isinstance(state, list):
        state_dict = state[0]
    else:
        state_dict = state

    m = SigNet().to(DEVICE).eval()
    m.load_state_dict(state_dict)
    _loaded_models[checkpoint_path] = m
    return m


# Default SigNet-F checkpoint included with repository (if present)
SIGNET_F_PATH = "models/signet_f_lambda_0.95.pth"


def load_default_signet_f() -> SigNet | None:
    """Try to load the repository's SigNet-F checkpoint.

    Returns the model or None if the file is not available or fails to load.
    """
    try:
        return load_model(SIGNET_F_PATH)
    except Exception:
        return None
