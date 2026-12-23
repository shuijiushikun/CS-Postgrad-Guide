"""放电片段、趋势约束与跨电池迁移。保留论文实验核心方法，精简为 CPU 对照入口。"""
import argparse
from copy import deepcopy

import numpy as np
import torch

from data_loader import load_nasa_battery
from preprocessing import (SEGMENTS, FeatureScaler, create_sequences,
                           extract_features_all_cycles, split_chronological)
from models import LSTMRegressor, AttentionLSTMRegressor
from losses import PhysicsLoss, MultiKernelMMD, fit_double_exponential


def samples(bid, directory, segment):
    df = load_nasa_battery(bid, directory)
    # 每次有效放电对应三项特征：片段时长、电流积分容量、最高温度。
    # 用过去五次预测下一次 SOH。实测完整容量只用于构造标签及其参考尺度。
    features, soh, cycles = extract_features_all_cycles(df, segment)
    print(bid, segment, f"有效循环 {len(cycles)}/{len(df)}")
    return split_chronological(*create_sequences(features, soh, cycles, window_size=5))


def run(args):
    torch.manual_seed(args.seed)
    torch.set_num_threads(1)
    sources = [samples(b, args.data_dir, args.segment) for b in ("B0005", "B0006", "B0007")]
    target = samples("B0018", args.data_dir, args.segment)
    scaler = FeatureScaler().fit(np.concatenate([s.train.X for s in sources]))

    def x(split):
        return torch.as_tensor(scaler.transform(split.X), dtype=torch.float32)

    def batch(split):
        return x(split), torch.Tensor(split.y), torch.Tensor(split.cycles)

    train = [batch(s.train) for s in sources]
    val = [batch(s.val) for s in sources]
    # 对照时只换一个因素。MMD 版在两种趋势约束基础上再加入域对齐。
    mode = args.method
    mono = mode in ("mono", "physics", "mmd")
    exp = mode in ("exp", "physics", "mmd")
    model = AttentionLSTMRegressor() if mode == "attention" else LSTMRegressor()
    criteria = []
    for s in sources:
        params = fit_double_exponential(s.train.cycles, s.train.y) if exp else None
        criteria.append(PhysicsLoss(0.10 if mono else 0, 0.05 if exp else 0, params))
    opt = torch.optim.Adam(model.parameters(), lr=0.001)
    mmd = MultiKernelMMD()
    # 只有域适应模式能看见目标电池前段的无标签特征。后段留给所有方法统一评估。
    adapt = x(target.train) if mode == "mmd" else None
    best, state, stale = float("inf"), None, 0
    for _ in range(args.epochs):
        model.train()
        opt.zero_grad()
        losses, hidden = [], []
        for criterion, (inputs, y, cycles) in zip(criteria, train):
            # 一块电池一批，保留时间顺序。不能把两块电池首尾拼起来算单调损失。
            h = model.forward_with_hidden(inputs)
            hidden.append(h)
            pred = model.head(h).squeeze(-1)
            loss, _ = criterion(pred, y, cycles)
            losses.append(loss)
        total = torch.stack(losses).mean()
        if adapt is not None:
            total = total + 0.001 * mmd(torch.cat(hidden), model.forward_with_hidden(adapt))
        total.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        # 所有方法只用源电池验证 MSE 选模型，避免不同损失项影响选模标准。
        model.eval()
        with torch.no_grad():
            score = torch.stack([((model(a) - b)**2).mean() for a, b, _ in val]).mean().item()
        if score < best:
            best, state, stale = score, deepcopy(model.state_dict()), 0
        else:
            stale += 1
            if stale >= 20:
                break
    if state is None:
        raise ValueError("验证损失无效，请检查特征与标签。")
    model.load_state_dict(state)
    with torch.no_grad():
        tx, ty, cycles = batch(target.test)
        error = model(tx) - ty
        print(args.segment, mode, "B0018", f"目标循环 {int(cycles[0])}～{int(cycles[-1])}",
              f"样本数 {len(ty)}，SOH MAE {100*error.abs().mean():.2f} 个百分点")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/nasa")
    parser.add_argument("--method", choices=["lstm", "attention", "mono", "exp", "physics", "mmd"],
                        default="lstm")
    parser.add_argument("--segment", choices=SEGMENTS, default="S2")
    parser.add_argument("--epochs", type=int, default=120)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("训练轮数必须为正")
    run(args)
