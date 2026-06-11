def cosine_similarity(a, b):
    score = (a * b).sum(dim=1).item()
    score = min(max(score, -0.9999), 0.9999)
    return score

def decide_from_similarities(
    centroid_similarity: float,
    per_reference_similarities: list[float],
):
    """Decision logic using cosine similarity (higher == more similar).

    Thresholds are the equivalents of the distance-based thresholds:
    - distance <= 0.10  -> similarity >= 0.90
    - distance <= 0.17  -> similarity >= 0.83
    - max_ref_distance <= 0.28 -> min_ref_similarity >= 0.72
    """
    min_ref = min(per_reference_similarities)

    # LOW RISK — auto accept
    if centroid_similarity >= 0.90 and min_ref >= 0.72:
        return "MATCH", "high"

    # MEDIUM RISK — manual review
    if centroid_similarity >= 0.83:
        return "POTENTIAL_FORGERY", "might_be_forgery"

    # HIGH RISK — reject
    return "NO_MATCH", "high"


def match_percentage_from_similarity(similarity: float) -> int:
    """Return a simple linear percentage from similarity (0.0-1.0 -> 0-100).

    This is a direct and intuitive mapping: similarity 0.93 -> 93.
    The result is clamped to the 0..100 range.
    """
    perc = int(similarity * 100)
    if perc < 0:
        return 0
    if perc > 100:
        return 100
    return perc
