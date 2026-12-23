"""历史完整放电已知时，用六维特征预测下一次容量增量。"""
import argparse
from copy import deepcopy

import numpy as np
import torch
from torch import nn

from data_loader import load_nasa_battery
from preprocessing import FeatureScaler, create_sequences, split_chronological


class MultiFeatureSOHLSTM(nn.Module):
    def __init__(self, input_size, hidden_size=32, num_layers=2):
        super().__init__()

        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=False,
            dropout=0.1 if num_layers > 1 else 0
        )

        self.fc = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Linear(hidden_size // 2, 1)
        )

    def forward(self, x):
        output, _ = self.lstm(x)
        last_output = output[-1, :, :]
        return self.fc(last_output)


def prepare(bid, directory):
    df = load_nasa_battery(bid, directory)
    # 容量、最高温度、平均温度、初始电压、最低电压、平均电流幅值。
    # 每一行来自一次已经完成的放电，不能把待预测循环的容量放进去。
    features = np.array([[r.capacity, r.temperature.max(), r.temperature.mean(),
                          r.voltage[0], r.voltage.min(), r.current.mean()]
                         for r in df.itertuples()])
    X, capacity, cycles = create_sequences(features, features[:, 0], df.cycle, 10)
    # 第一个样本输入第 1～10 次放电，标签为第 11 次容量减去第 10 次容量。
    delta = capacity - X[:, -1, 0]
    return split_chronological(X, delta, cycles), features[:5, 0].mean()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/nasa")
    parser.add_argument("--epochs", type=int, default=100)
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("训练轮数必须为正")
    torch.manual_seed(42)
    torch.set_num_threads(1)
    # 先按电池开窗、切分，再合并训练样本，防止窗口从一块电池滑到另一块。
    groups = {b: prepare(b, args.data_dir) for b in ("B0005", "B0006", "B0007")}
    train = [s.train for s, _ in groups.values()]
    val = [s.val for s, _ in groups.values()]
    scaler = FeatureScaler().fit(np.concatenate([s.X for s in train]))
    dy = np.concatenate([s.y for s in train])
    mean, scale = dy.mean(), max(dy.std(), 1e-8)

    def batch(parts):
        x = scaler.transform(np.concatenate([s.X for s in parts]))
        y = (np.concatenate([s.y for s in parts]) - mean) / scale
        # 原模型 batch_first=False，时间步在前，输出的最后一行对应每个样本的最后一步。
        return torch.Tensor(x).transpose(0, 1), torch.Tensor(y)

    x, y = batch(train)
    vx, vy = batch(val)
    model = MultiFeatureSOHLSTM(6)
    opt = torch.optim.Adam(model.parameters(), lr=0.003)
    mse = nn.MSELoss()
    best, state = float("inf"), None
    for _ in range(args.epochs):
        model.train()
        opt.zero_grad()
        mse(model(x).squeeze(-1), y).backward()
        opt.step()
        model.eval()
        with torch.no_grad():
            score = mse(model(vx).squeeze(-1), vy).item()
        if score < best:
            best, state = score, deepcopy(model.state_dict())
    if state is None:
        raise ValueError("验证损失无效，请检查观测值。")
    model.load_state_dict(state)
    with torch.no_grad():
        for bid, (split, ref) in groups.items():
            test = split.test
            tx, _ = batch([test])
            # 预测容量 = 上一次容量 + 预测增量。每块电池的参考容量单独计算。
            last = test.X[:, -1, 0]
            pred = last + model(tx).squeeze(-1).numpy() * scale + mean
            actual = last + test.y
            mae = np.abs(pred - actual).mean()
            print(bid, f"容量 MAE {mae:.4f} Ah，SOH MAE {100*mae/ref:.2f} 个百分点，"
                       f"零增量基线 MAE {np.abs(test.y).mean():.4f} Ah")


if __name__ == "__main__":
    main()
