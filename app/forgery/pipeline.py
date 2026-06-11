import statistics
from typing import List

import torch
import torch.nn.functional as F

from app.preprocess import preprocess_from_bytes
from app.embedding import extract_embedding
from app.similarity import cosine_similarity, decide_from_similarities, match_percentage_from_similarity
from app.model import load_default_signet_f, SIGNET_F_PATH


def staged_verify_pipeline(ref_files: List[bytes], test_bytes: bytes) -> dict:
    """Two-stage verification pipeline.

    Inputs:
      - ref_files: list of raw bytes of reference images
      - test_bytes: raw bytes of the test image

    Returns a dictionary equivalent to the `/staged_verify` response.
    """
    # delegate to smaller functions
    stage1, test_tensors = signet_stage(ref_files, test_bytes)

    # If stage1 is NO_MATCH, exit early (different user)
    if stage1["decision"] == "NO_MATCH":
        return {"final_decision": stage1["decision"], "stages": {"stage1": stage1}, "note": "Stage2 not run (no match in SigNet)."}

    # Try to load bundled SigNet-F and run stage2
    model_f = load_default_signet_f()
    if model_f is None:
        return {"final_decision": stage1["decision"], "stages": {"stage1": stage1}, "note": f"Stage2 did not run (no bundled SigNet-F at {SIGNET_F_PATH})."}

    stage2 = signetf_stage(ref_files, test_tensors, model_f)

    return {"final_decision": stage2["decision"], "stages": {"stage1": stage1, "stage2": stage2}}


def signet_stage(ref_files: List[bytes], test_bytes: bytes):
    """Run Stage 1 using the default SigNet model.

    Returns (stage1_dict, test_tensors)
    """
    all_ref_embs = []
    for ref_bytes in ref_files:
        ref_tensors = preprocess_from_bytes(ref_bytes)
        ref_embs = [extract_embedding(t) for t in ref_tensors]
        all_ref_embs.extend(ref_embs)

    ref_stack = torch.cat(all_ref_embs, dim=0)
    ref_proto = F.normalize(ref_stack.mean(dim=0, keepdim=True), p=2, dim=1)

    test_tensors = preprocess_from_bytes(test_bytes)
    test_embs = [extract_embedding(t) for t in test_tensors]

    centroid_similarities = [cosine_similarity(ref_proto, t) for t in test_embs]
    centroid_similarity = statistics.median(centroid_similarities)

    per_ref_similarities = []
    for ref_bytes in ref_files:
        ref_tensors = preprocess_from_bytes(ref_bytes)
        ref_embs = [extract_embedding(t) for t in ref_tensors]
        sims = [cosine_similarity(r, t) for r in ref_embs for t in test_embs]
        per_ref_similarities.append(statistics.median(sims))

    min_ref_similarity = min(per_ref_similarities)

    decision1, confidence1 = decide_from_similarities(
        centroid_similarity=centroid_similarity,
        per_reference_similarities=per_ref_similarities,
    )

    percentage1 = match_percentage_from_similarity(centroid_similarity)

    stage1 = {
        "decision": decision1,
        "confidence": confidence1,
        "match_percentage": percentage1,
        "centroid_similarity": centroid_similarity,
        "min_reference_similarity": min_ref_similarity,
        "reference_similarities": per_ref_similarities,
    }

    return stage1, test_tensors


def signetf_stage(ref_files: List[bytes], test_tensors: list, model_f) -> dict:
    """Run Stage 2 using the provided SigNet-F model.

    Returns stage2_dict.
    """
    all_ref_embs_f = []
    for ref_bytes in ref_files:
        ref_tensors = preprocess_from_bytes(ref_bytes)
        ref_embs = [extract_embedding(t, model_override=model_f) for t in ref_tensors]
        all_ref_embs_f.extend(ref_embs)

    ref_stack_f = torch.cat(all_ref_embs_f, dim=0)
    ref_proto_f = F.normalize(ref_stack_f.mean(dim=0, keepdim=True), p=2, dim=1)

    test_embs_f = [extract_embedding(t, model_override=model_f) for t in test_tensors]

    centroid_similarities_f = [cosine_similarity(ref_proto_f, t) for t in test_embs_f]
    centroid_similarity_f = statistics.median(centroid_similarities_f)

    per_ref_similarities_f = []
    for ref_bytes in ref_files:
        ref_tensors = preprocess_from_bytes(ref_bytes)
        ref_embs = [extract_embedding(t, model_override=model_f) for t in ref_tensors]
        sims = [cosine_similarity(r, t) for r in ref_embs for t in test_embs_f]
        per_ref_similarities_f.append(statistics.median(sims))

    min_ref_similarity_f = min(per_ref_similarities_f)

    decision2, confidence2 = decide_from_similarities(
        centroid_similarity=centroid_similarity_f,
        per_reference_similarities=per_ref_similarities_f,
    )

    percentage2 = match_percentage_from_similarity(centroid_similarity_f)

    stage2 = {
        "decision": decision2,
        "confidence": confidence2,
        "match_percentage": percentage2,
        "centroid_similarity": centroid_similarity_f,
        "min_reference_similarity": min_ref_similarity_f,
        "reference_similarities": per_ref_similarities_f,
        "model_path": SIGNET_F_PATH,
    }

    return stage2
