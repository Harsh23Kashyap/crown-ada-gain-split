# tests

Unit tests for the bound code and the runner rules: soundness against 4,000 sampled points per case for 4 slope-rule pairs and 2 norms, exactness at ε = 0, no intermediate part with one hidden layer, the slope rules, bisection tightness, the target rule, the runner's refusal to overwrite, and the share, decision and sign-test rules. 16 of 16 passed on 1 December 2026.

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```
