"""Image and target rule: a seeded permutation of the 10,000 test images, misclassified images skipped.

The first DEV_N correct images are the development slice; the next images form the evaluation cohort.
"""
import numpy as np

from . import mlp

PERMUTATION_SEED = 2018
DEV_N = 20


def correct_in_order(weights, biases, x, y):
    order = np.random.default_rng(PERMUTATION_SEED).permutation(len(x))
    pred = mlp.logits(weights, biases, x[order]).argmax(axis=1)
    return [int(i) for i, p in zip(order, pred) if p == y[i]]


def target_for(index, label):
    others = [c for c in range(10) if c != label]
    return others[int(np.random.default_rng(index).integers(len(others)))]


def dev_slice(weights, biases, x, y):
    return correct_in_order(weights, biases, x, y)[:DEV_N]


def evaluation_cohort(weights, biases, x, y, n):
    return correct_in_order(weights, biases, x, y)[DEV_N:DEV_N + n]
