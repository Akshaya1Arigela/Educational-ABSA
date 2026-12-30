"""Bi-LSTM classifier used by notebooks/train_bilstm.py and the backend.

The model consumes token ids produced by the tokenizer stored next to the
checkpoint and outputs 3 sentiment logits (Negative / Neutral / Positive).
"""

from __future__ import annotations

import torch
import torch.nn as nn


class BiLSTMClassifier(nn.Module):
    def __init__(
        self,
        vocab_size: int,
        embed_dim: int = 128,
        hidden_dim: int = 128,
        output_dim: int = 3,
        num_layers: int = 2,
        dropout: float = 0.3,
    ):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            embed_dim,
            hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim * 2, output_dim)

    def forward(self, input_ids, attention_mask=None, **_: object):
        emb = self.dropout(self.embedding(input_ids))
        if attention_mask is not None:
            lengths = attention_mask.sum(dim=1).clamp(min=1).cpu()
            packed = nn.utils.rnn.pack_padded_sequence(
                emb, lengths, batch_first=True, enforce_sorted=False
            )
            packed_out, _ = self.lstm(packed)
            out, _ = nn.utils.rnn.pad_packed_sequence(packed_out, batch_first=True)
            idx = (lengths - 1).view(-1, 1, 1).expand(-1, 1, out.size(-1))
            hidden = out.gather(1, idx).squeeze(1)
        else:
            _, (hidden, _) = self.lstm(emb)
            hidden = torch.cat([hidden[-2], hidden[-1]], dim=-1)
        return self.fc(self.dropout(hidden))
