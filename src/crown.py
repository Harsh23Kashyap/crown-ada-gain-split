"""Linear bound propagation for ReLU MLPs: Fast-Lin and CROWN-Ada lower slopes (arXiv 1811.00866v1, Section 3).

Layer j computes z_j = W_j h_j + b_j with h_0 = x and h_{j+1} = relu(z_j). Bounds hold on the l_p ball of
radius eps around x0; q is the dual norm order (q = 1 for p = inf, q = 2 for p = 2).
"""
import numpy as np

RULES = ("fastlin", "ada")


def relax(l, u, rule):
    """Linear bounds on relu over [l, u]: slope_lo * z <= relu(z) <= slope_up * z + icpt_up."""
    active = l >= 0
    unstable = (l < 0) & (u > 0)
    slope_up = active.astype(np.float64)
    icpt_up = np.zeros_like(l)
    slope_lo = active.astype(np.float64)
    lu, uu = l[unstable], u[unstable]
    chord = uu / (uu - lu)
    slope_up[unstable] = chord
    icpt_up[unstable] = -chord * lu
    if rule == "fastlin":
        slope_lo[unstable] = chord
    elif rule == "ada":
        slope_lo[unstable] = (uu >= -lu).astype(np.float64)
    else:
        raise ValueError(f"unknown rule {rule}")
    return slope_up, icpt_up, slope_lo


def linear_bounds(weights, biases, k, spec, pre_bounds, rule, x0, eps, q):
    """Lower and upper bounds of spec @ z_k. spec=None means the identity; pre_bounds[j] bounds z_j for j < k."""
    a_lo = weights[k].copy() if spec is None else spec @ weights[k]
    c_lo = biases[k].copy() if spec is None else spec @ biases[k]
    a_up, c_up = a_lo.copy(), c_lo.copy()
    for j in range(k - 1, -1, -1):
        slope_up, icpt_up, slope_lo = relax(*pre_bounds[j], rule)
        pos, neg = np.maximum(a_lo, 0.0), np.minimum(a_lo, 0.0)
        c_lo = c_lo + neg @ icpt_up
        a_lo = pos * slope_lo + neg * slope_up
        pos, neg = np.maximum(a_up, 0.0), np.minimum(a_up, 0.0)
        c_up = c_up + pos @ icpt_up
        a_up = pos * slope_up + neg * slope_lo
        c_lo, a_lo = c_lo + a_lo @ biases[j], a_lo @ weights[j]
        c_up, a_up = c_up + a_up @ biases[j], a_up @ weights[j]
    lower = a_lo @ x0 - eps * np.linalg.norm(a_lo, ord=q, axis=1) + c_lo
    upper = a_up @ x0 + eps * np.linalg.norm(a_up, ord=q, axis=1) + c_up
    return lower, upper


def hidden_bounds(weights, biases, x0, eps, q, rule):
    bounds = []
    for k in range(len(weights) - 1):
        bounds.append(linear_bounds(weights, biases, k, None, bounds, rule, x0, eps, q))
    return bounds


def margin_spec(n_out, label, target):
    spec = np.zeros((1, n_out))
    spec[0, label], spec[0, target] = 1.0, -1.0
    return spec


def margin_lower(weights, biases, x0, eps, q, label, target, inter_rule, final_rule):
    """Certified lower bound of logit[label] - logit[target]; intermediate and final passes may use different rules."""
    bounds = hidden_bounds(weights, biases, x0, eps, q, inter_rule)
    spec = margin_spec(weights[-1].shape[0], label, target)
    lower, _ = linear_bounds(weights, biases, len(weights) - 1, spec, bounds, final_rule, x0, eps, q)
    return float(lower[0])


def certified_eps(weights, biases, x0, q, label, target, inter_rule, final_rule, start=0.01, steps=20):
    """Largest eps (bisection) with a positive certified margin; bracket by doubling from `start`."""
    def ok(e):
        return margin_lower(weights, biases, x0, e, q, label, target, inter_rule, final_rule) > 0
    lo, hi = 0.0, start
    while ok(hi):
        lo, hi = hi, hi * 2.0
        if hi > 1e3:
            return float("inf")
    for _ in range(steps):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def unstable_stats(weights, biases, x0, eps, q, rule):
    """Per hidden layer: count of unstable neurons and mean interval width u - l."""
    out = []
    for l, u in hidden_bounds(weights, biases, x0, eps, q, rule):
        out.append({"unstable": int(((l < 0) & (u > 0)).sum()), "mean_width": float((u - l).mean())})
    return out
