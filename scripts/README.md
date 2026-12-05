# scripts

The runners. Each writes its outputs under results/ and refuses to overwrite earlier ones.

- train_model.py: trains the MNIST 3×[1024] ReLU MLP once (seed 0, 10 epochs) into results/model/.
- run_baseline.py: Fast-Lin against CROWN-Ada on the 20 development images, into results/baseline/.
- power_check.py: the discriminating-power check on the development slice, which set the cohort to 95 images.
- run_extension.py: the sealed extension, four variants for each of the 95 cohort images, into results/extension/. It checks results/freeze.json first.
- rerun_extension.py: calls run_extension.py's main() unchanged with its outputs pointed at results/rerun/.
- launch.py: runs one of the above under a gzip receipt in results/receipts/ with a credential-free environment. It imports the receipt helper from the prt toolkit (PRT_TOOLKIT, default ../../toolkit).
- common.py: paths, write-once outputs and the seal check, with a local copy of the seal check for use without the toolkit.

```
python3 scripts/launch.py train train_model.py
python3 scripts/launch.py baseline run_baseline.py
python3 scripts/launch.py extension run_extension.py
python3 scripts/launch.py rerun rerun_extension.py
```

Without the toolkit, run a runner directly with `environment/.venv/bin/python scripts/<runner>.py`; no receipt is written.
