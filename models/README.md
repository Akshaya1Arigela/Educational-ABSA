# Model artefacts

Trained checkpoints live here (git-ignored because of size):

```
models/
├── bilstm/
│   ├── bilstm.pt          # state_dict
│   ├── arch.json          # vocab_size, embed_dim, hidden_dim, output_dim, tokenizer
│   └── ...tokenizer files
└── bert/
    ├── config.json
    ├── model.safetensors
    └── tokenizer files
```

Train with:

```bash
python notebooks/train_bilstm.py --epochs 10
python notebooks/train_bert.py --epochs 3
```

Then set `ACTIVE_MODEL=bilstm` or `ACTIVE_MODEL=bert` in `backend/.env`.
If a checkpoint is missing the API automatically falls back to the lexicon model.
