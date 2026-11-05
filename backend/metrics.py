"""Comparable link and weight scores for directed, loop-free networks."""

import numpy as np


def score_matrices(truth, estimate):
    actual = np.asarray(truth, dtype=float)
    predicted = np.asarray(estimate, dtype=float)
    if actual.shape != predicted.shape or actual.ndim != 2 or actual.shape[0] != actual.shape[1]:
        raise ValueError('truth and estimate must be equally sized square matrices')
    if not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError('network weights must be finite')
    if (actual < 0).any() or (predicted < 0).any():
        raise ValueError('network weights must be nonnegative')

    mask = ~np.eye(len(actual), dtype=bool)
    a = actual[mask]
    b = predicted[mask]
    observed_links = a > 0
    estimated_links = b > 0
    tp = int(np.count_nonzero(observed_links & estimated_links))
    fp = int(np.count_nonzero(~observed_links & estimated_links))
    fn = int(np.count_nonzero(observed_links & ~estimated_links))
    tn = int(np.count_nonzero(~observed_links & ~estimated_links))

    union = tp + fp + fn
    jaccard = tp / union if union else 1.0
    precision = tp / (tp + fp) if tp + fp else (1.0 if not observed_links.any() else 0.0)
    norm = float(np.linalg.norm(a) * np.linalg.norm(b))
    cosine = float(np.dot(a, b) / norm) if norm else (1.0 if not a.any() and not b.any() else 0.0)

    # Appendix A.4 prints symmetric KL / 2 under a Jensen label. It is
    # infinite if the normalized distributions have different support.
    symmetric_kl = None
    js = None
    if a.sum() > 0 and b.sum() > 0:
        p = a / a.sum()
        q = b / b.sum()
        middle = (p + q) / 2
        js = float((np.sum(p[p > 0] * np.log(p[p > 0] / middle[p > 0]))
                    + np.sum(q[q > 0] * np.log(q[q > 0] / middle[q > 0]))) / 2)
        if np.array_equal(p > 0, q > 0):
            support = p > 0
            symmetric_kl = float((np.sum(p[support] * np.log(p[support] / q[support]))
                                  + np.sum(q[support] * np.log(q[support] / p[support]))) / 2)

    return {
        'jaccard': jaccard,
        'precision': precision,
        'cosine': cosine,
        'paper_symmetric_kl': symmetric_kl,
        'jensen_shannon': js,
        'actual_links': tp + fn,
        'predicted_links': tp + fp,
        'true_links': tp,
        'true_nonlinks': tn,
        'false_links': fp,
        'missed_links': fn,
        'actual_density': (tp + fn) / len(a) if len(a) else 0.0,
        'predicted_density': (tp + fp) / len(a) if len(a) else 0.0,
    }
