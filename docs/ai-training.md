# AI temperature correction (experimental)

Install ml/requirements.txt and export matching forecast snapshots and observed station data as described in forecast-data.md. Run from repository root:

```sh
python -m pip install -r ml/requirements.txt
python -m ml.train --dataset data/training.csv --station 0200E
```

Training requires at least 81 distinct target days and enough labels available before each validation cutoff. Older observations downloaded today cannot be assumed to have been available in the past; the current conservative implementation may therefore reject retrospective datasets. Record availability prospectively. Train per station/provider/model. Models predict residual errors relative to the numerical forecast. Random Forest, XGBoost and LightGBM are compared on chronological validation folds, and the final fold is reserved for acceptance against the uncorrected forecast. Reports include MAE by lead. If the candidate does not improve holdout MAE, no model is saved and baseline is selected. Artifacts remain local and should only be loaded from trusted sources.

Current scope: daily high/low temperature only; no production API inference, uncertainty estimates, rain calibration or live training results yet. Synthetic tests validate mechanics, not real-world accuracy. Previous Runs hourly data still needs daily aggregation and explicit label-availability policy.
