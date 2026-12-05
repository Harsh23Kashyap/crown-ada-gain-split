"""ReLU MLP: training with Nesterov SGD (recipe after train_nlayer.py in the released code) and weight files."""
import numpy as np


def init(sizes, rng):
    weights, biases = [], []
    for fan_in, fan_out in zip(sizes[:-1], sizes[1:]):
        limit = np.sqrt(6.0 / fan_in)
        weights.append(rng.uniform(-limit, limit, size=(fan_out, fan_in)).astype(np.float32))
        biases.append(np.zeros(fan_out, dtype=np.float32))
    return weights, biases


def logits(weights, biases, x):
    h = x
    for w, b in zip(weights[:-1], biases[:-1]):
        h = np.maximum(h @ w.T + b, 0.0)
    return h @ weights[-1].T + biases[-1]


def train(x, y, hidden, epochs, batch, lr, decay, momentum, seed, log=None):
    rng = np.random.default_rng(seed)
    weights, biases = init([x.shape[1], *hidden, 10], rng)
    params = weights + biases
    velocity = [np.zeros_like(p) for p in params]
    x = x.astype(np.float32)
    step = 0
    for epoch in range(epochs):
        order = rng.permutation(len(x))
        for start in range(0, len(x), batch):
            idx = order[start:start + batch]
            acts = [x[idx]]
            for w, b in zip(weights[:-1], biases[:-1]):
                acts.append(np.maximum(acts[-1] @ w.T + b, 0.0))
            out = acts[-1] @ weights[-1].T + biases[-1]
            out -= out.max(axis=1, keepdims=True)
            grad = np.exp(out)
            grad /= grad.sum(axis=1, keepdims=True)
            grad[np.arange(len(idx)), y[idx]] -= 1.0
            grad /= len(idx)
            g_w, g_b = [None] * len(weights), [None] * len(weights)
            for j in range(len(weights) - 1, -1, -1):
                g_w[j] = grad.T @ acts[j]
                g_b[j] = grad.sum(axis=0)
                if j > 0:
                    grad = (grad @ weights[j]) * (acts[j] > 0)
            # Keras SGD semantics: time-based decay of the rate, Nesterov momentum.
            rate = lr / (1.0 + decay * step)
            for p, v, g in zip(params, velocity, g_w + g_b):
                v *= momentum
                v -= rate * g
                p += momentum * v - rate * g
            step += 1
        if log:
            log(epoch, step)
    return weights, biases


def save(f, weights, biases):
    arrays = {f"W{i}": w for i, w in enumerate(weights)} | {f"b{i}": b for i, b in enumerate(biases)}
    np.savez(f, **arrays)


def load(path):
    with np.load(path, allow_pickle=False) as z:
        n = len([k for k in z.files if k.startswith("W")])
        weights = [z[f"W{i}"].astype(np.float64) for i in range(n)]
        biases = [z[f"b{i}"].astype(np.float64) for i in range(n)]
    return weights, biases
