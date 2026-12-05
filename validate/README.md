# validate

Checks written separately from the producer code. Neither file imports anything from src/ or scripts/.

- validate_extension.py: recomputes the primary endpoint S, its bootstrap interval, the secondary measures and the ordering test from results/extension/, and checks the seal, the cohort, the labels, the targets, the receipt and the MNIST test files. It then plants 6 corruptions and expects each to be rejected. Needs numpy and MNIST_DIR. `--write` creates results/extension-validation.json and refuses to replace it.
- compare_rerun.py: compares results/rerun/ with results/extension/ under the Rerun tolerance in PROTOCOL.md. Standard library only. `--write` creates results/rerun.json and refuses to replace it.

```
environment/.venv/bin/python -B validate/validate_extension.py
python3 -B validate/compare_rerun.py
```

Without `--write`, both print their record and change no file.
