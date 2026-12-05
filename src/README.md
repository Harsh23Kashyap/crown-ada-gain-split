# src

The bound code and its inputs, numpy only. Every file here is sealed in results/freeze.json; editing one makes the runners refuse to start.

- crown.py: linear bound propagation for ReLU MLPs with Fast-Lin or CROWN-Ada lower slopes (arXiv 1811.00866v1, Section 3), set separately for the intermediate bounds and the final backward pass, plus the certified-radius search.
- mlp.py: the ReLU MLP, its training loop (Nesterov SGD, recipe after the released train_nlayer.py) and weight files loaded with `allow_pickle=False`.
- mnist.py: reads the four standard MNIST idx files from MNIST_DIR, checks each sha256 and scales pixels to [-0.5, 0.5].
- cohort.py: the seeded image and target rule (a permutation of the 10,000 test images, misclassified images skipped).

Nothing here runs on its own. The runners in scripts/ import these modules, and tests/ checks them:

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```
