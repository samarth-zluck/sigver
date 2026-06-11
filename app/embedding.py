import torch
import torch.nn.functional as F
from app.model import model


def extract_embedding(x: torch.Tensor, model_override=None) -> torch.Tensor:
    """Extract L2-normalized embedding from tensor `x`.

    If `model_override` is provided, use it instead of the default `model`.
    """
    m = model_override if model_override is not None else model
    with torch.no_grad():
        emb = m(x)
        emb = F.normalize(emb, p=2, dim=1)
    return emb
