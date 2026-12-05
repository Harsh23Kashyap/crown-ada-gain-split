# Exposure ledger

What was computed on test data before the protocol seal. Evaluation cohort rule: `src/cohort.py` (permutation seed 2018, misclassified images skipped; positions 1 to 20 are the development slice, positions 21 to 115 the evaluation cohort).

| Date | Script | Data touched | What was seen |
|---|---|---|---|
| 2026-12-01 | scripts/train_model.py | 60,000 MNIST training images; 10,000 test images | training loss path (not logged per step), test accuracy 98.03% |
| 2026-12-01 | scripts/run_baseline.py | predictions on all 10,000 test images (to skip misclassified ones); certified bounds on the 20 development images | Fast-Lin and CROWN-Ada bounds on test indices 2924, 5527, 9203, 857, 615, 5720, 1425, 6358, 5141, 1079, 5958, 8935, 8529, 2307, 1258, 61, 762, 4028, 7885, 6273 |
| 2026-12-01 | scripts/power_check.py | the 20 development bounds above | gain mean, SD and coefficient of variation |

Not computed before the seal: any bound on the 95 evaluation-cohort images, and the two mixed variants (Fast-Lin intermediate with CROWN-Ada final pass, and the reverse) on any image, development slice included.
