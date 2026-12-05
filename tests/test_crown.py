import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [PKG, os.path.join(PKG, "scripts")]

from src import cohort, crown, mlp  # noqa: E402

import run_extension  # noqa: E402

COMBOS = [(i, f) for i in crown.RULES for f in crown.RULES]


def tiny_net(sizes, seed):
    rng = np.random.default_rng(seed)
    weights = [rng.normal(0, 1 / np.sqrt(a), size=(b, a)) for a, b in zip(sizes[:-1], sizes[1:])]
    biases = [rng.normal(0, 0.1, size=b) for b in sizes[1:]]
    return weights, biases


def ball(x0, eps, p, n, rng):
    if p == "inf":
        return x0 + rng.uniform(-eps, eps, size=(n, x0.size))
    d = rng.normal(size=(n, x0.size))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return x0 + d * eps * rng.uniform(0, 1, size=(n, 1)) ** (1 / x0.size)


@pytest.mark.parametrize("p,q", [("inf", 1), ("2", 2)])
@pytest.mark.parametrize("inter,final", COMBOS)
def test_bounds_are_sound(p, q, inter, final):
    rng = np.random.default_rng(1)
    weights, biases = tiny_net([6, 12, 12, 4], seed=3)
    x0 = rng.normal(size=6)
    pts = ball(x0, 0.4, p, 4000, rng)
    out = mlp.logits(weights, biases, pts)
    for label in range(4):
        for target in range(4):
            if label == target:
                continue
            lb = crown.margin_lower(weights, biases, x0, 0.4, q, label, target, inter, final)
            assert lb <= (out[:, label] - out[:, target]).min() + 1e-9
    bounds = crown.hidden_bounds(weights, biases, x0, 0.4, q, inter)
    h = pts
    for (l, u), w, b in zip(bounds, weights[:-1], biases[:-1]):
        z = h @ w.T + b
        assert (z >= l - 1e-9).all() and (z <= u + 1e-9).all()
        h = np.maximum(z, 0)


def test_zero_radius_is_exact():
    weights, biases = tiny_net([5, 8, 8, 3], seed=4)
    x0 = np.random.default_rng(2).normal(size=5)
    out = mlp.logits(weights, biases, x0[None])[0]
    for inter, final in COMBOS:
        lb = crown.margin_lower(weights, biases, x0, 0.0, 1, 0, 2, inter, final)
        assert lb == pytest.approx(out[0] - out[2], abs=1e-9)


def test_one_hidden_layer_has_no_intermediate_part():
    weights, biases = tiny_net([6, 30, 4], seed=5)
    x0 = np.random.default_rng(3).normal(size=6)
    for final in crown.RULES:
        a = crown.margin_lower(weights, biases, x0, 0.3, 1, 0, 1, "fastlin", final)
        b = crown.margin_lower(weights, biases, x0, 0.3, 1, 0, 1, "ada", final)
        assert a == b


def test_ada_lower_slope_is_zero_or_one():
    l, u = np.array([-2.0, -1.0, 0.5, -3.0]), np.array([1.0, 3.0, 2.0, -1.0])
    _, _, lo_ada = crown.relax(l, u, "ada")
    _, _, lo_fl = crown.relax(l, u, "fastlin")
    assert list(lo_ada) == [0.0, 1.0, 1.0, 0.0]
    assert lo_fl[0] == pytest.approx(1 / 3) and lo_fl[1] == pytest.approx(0.75)


def test_certified_eps_is_positive_and_tight():
    weights, biases = tiny_net([6, 16, 16, 3], seed=6)
    x0 = np.random.default_rng(4).normal(size=6)
    label = int(mlp.logits(weights, biases, x0[None])[0].argmax())
    target = (label + 1) % 3
    eps = crown.certified_eps(weights, biases, x0, 1, label, target, "ada", "ada", start=0.001, steps=30)
    assert crown.margin_lower(weights, biases, x0, eps, 1, label, target, "ada", "ada") > 0
    assert crown.margin_lower(weights, biases, x0, eps * 1.01 + 1e-9, 1, label, target, "ada", "ada") <= 0


def test_targets_are_deterministic_and_never_the_label():
    for i in range(200):
        for label in range(10):
            t = cohort.target_for(i, label)
            assert t != label and t == cohort.target_for(i, label)


def test_runner_refuses_without_seal_or_on_existing_output(tmp_path):
    assert run_extension.preflight(str(tmp_path)) == ["no seal: results/freeze.json is missing"]
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    seal = {"files": {"a.txt": "0" * 64}}
    (tmp_path / "results" / "freeze.json").write_text(json.dumps(seal))
    assert any(p.startswith("changed: a.txt") for p in run_extension.preflight(str(tmp_path)))
    (tmp_path / "results" / "extension").mkdir()
    assert any("refusing to overwrite" in p for p in run_extension.preflight(str(tmp_path)))


def test_share_and_decision():
    rows = [{"fastlin/fastlin": 1.0, "ada/ada": 2.0, "fastlin/ada": 1.4, "ada/fastlin": 1.5}] * 3
    s = run_extension.share(rows)
    assert s["final_pass_share"] == pytest.approx(0.4) and s["intermediate_share"] == pytest.approx(0.5)
    assert run_extension.decide(0.3, 0.6).startswith("supported")
    assert run_extension.decide(0.8, 0.95).startswith("not supported")
    assert run_extension.decide(0.9, 1.1).startswith("tie")
    assert run_extension.decide(0.6, 0.9) == "inconclusive"
    assert run_extension.decide(0.3, 0.6, excluded=6).startswith("inconclusive")
    bad = dict(rows[0], **{"ada/ada": float("inf")})
    assert len(run_extension.usable(rows + [bad])) == 3


def test_ordering_sign_test():
    rows = [{"fastlin/fastlin": 1.0, "ada/ada": 1.2}] * 12
    o = run_extension.ordering(rows)
    assert o["discordant"] == 12 and o["ada_above"] == 12 and not o["inconclusive"]
    assert o["sign_test_p_two_sided"] == pytest.approx(2 / 2 ** 12)
    assert run_extension.ordering(rows[:5])["inconclusive"]
