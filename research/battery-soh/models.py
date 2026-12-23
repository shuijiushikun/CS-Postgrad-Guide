"""Model definitions for SOH estimation experiments."""

from __future__ import annotations

try:
    import torch
    import torch.nn as nn
except ImportError as exc:  # pragma: no cover - import guidance
    raise ImportError("torch is required for model training. Run: pip install -r requirements.txt") from exc


class LSTMRegressor(nn.Module):
    """LSTM baseline for sequence-to-one SOH regression."""

    def __init__(self, input_size=3, hidden_size=64, num_layers=2, dropout=0.2):
        super().__init__()
        lstm_dropout = dropout if num_layers > 1 else 0.0
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=lstm_dropout,
            batch_first=True,
        )
        self.head = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid(),
        )

    def forward_with_hidden(self, x):
        out, _ = self.lstm(x)
        return out[:, -1, :]

    def forward(self, x):
        hidden = self.forward_with_hidden(x)
        return self.head(hidden).squeeze(-1)


class AttentionLSTMRegressor(nn.Module):
    """LSTM followed by multi-head self attention."""

    def __init__(self, input_size=3, hidden_size=64, num_layers=2, num_heads=4, dropout=0.2):
        super().__init__()
        lstm_dropout = dropout if num_layers > 1 else 0.0
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=lstm_dropout,
            batch_first=True,
        )
        self.attention = nn.MultiheadAttention(
            embed_dim=hidden_size,
            num_heads=num_heads,
            dropout=dropout,
            batch_first=True,
        )
        self.head = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid(),
        )

    def forward_with_hidden(self, x):
        lstm_out, _ = self.lstm(x)
        attn_out, _ = self.attention(lstm_out, lstm_out, lstm_out, need_weights=False)
        return attn_out[:, -1, :]

    def forward(self, x):
        hidden = self.forward_with_hidden(x)
        return self.head(hidden).squeeze(-1)
