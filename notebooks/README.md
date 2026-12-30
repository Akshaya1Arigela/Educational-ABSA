# Notebooks & training

| File | Purpose |
|---|---|
| `eda.py` | Dataset exploration → prints + `docs/metrics/eda_overview.png` |
| `train_bilstm.py` | Train the Bi-LSTM classifier → `models/bilstm/` |
| `train_bert.py` | Fine-tune BERT → `models/bert/` |

Run from the project root:

```bash
python notebooks/eda.py
python notebooks/train_bilstm.py --epochs 10
python notebooks/train_bert.py --epochs 3
```

Use `--limit 500` on the training scripts for a fast smoke run.

> Prefer Jupyter? `jupyter notebook` and copy these scripts into `.ipynb` cells —
> they are written as plain modules so they stay importable from the backend too.
