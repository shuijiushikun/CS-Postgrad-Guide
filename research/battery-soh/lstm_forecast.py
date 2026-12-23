"""
两层 LSTM 对模拟电池 SOH 做滚动单步预测。

默认用过去 10 次的观测预测下一次。按时间切分数据，用验证集选模型，
在测试区间与“直接沿用上一次观测”比较。CPU 运行，无需外部数据或权重。
"""

import argparse
from copy import deepcopy
from pathlib import Path
from tempfile import mkdtemp

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


# ============================================================
# 第 1 步　生成模拟 SOH，再构造滑窗
# ============================================================
def generate_soh_data(num_cycles=200, initial_soh=1.0, decay_rate=0.001):
    """生成模拟的电池 SOH 数据。

    num_cycles 为循环次数，initial_soh 为初始 SOH 值，decay_rate 为每次循环的衰减量。
    每个点都从上一个点继续变化，返回一维 SOH 序列。
    """
    rng = np.random.RandomState(42)  # 局部随机数生成器，方便复现和调试
    values = []
    soh = initial_soh
    for _ in range(num_cycles):
        # 每次平均下降 0.001，同时叠加一个随机扰动。个别点也可能回升。
        # 0.7 是这段模拟序列的下界。它没有拟合真实电池的物理规律。
        noise = rng.normal(0, 0.005)
        soh = max(0.7, soh - decay_rate + noise)
        values.append(soh)
    return torch.tensor(values, dtype=torch.float32)


def prepare_data(sequence, window_size):
    """返回原尺度窗口、原尺度目标、两条切分线和仅从训练期获得的缩放参数。"""
    if sequence.ndim != 1 or not torch.isfinite(sequence).all():
        raise ValueError("需要一条没有缺失值的一维序列。")
    if not 1 <= window_size < len(sequence):
        raise ValueError("窗口长度必须大于 0 且小于观测总数。")

    # 别忘了多取一个数。前面是输入，最后一个才是本次要预测的标签。
    windows = sequence.unfold(0, window_size + 1, 1)
    X, y = windows[:, :-1], windows[:, -1]

    # ============================================================
    # 第 2 步　按目标出现的时间切分，约 70% / 15% / 15%
    # ============================================================
    # 默认 200 - 10 = 190 条样本。按从 1 开始的循环编号来数：
    # 训练的目标是第 11～143 次，验证是第 144～171 次，测试是第 172～200 次。
    # 第 172 次只用 162～171。预测 173 时，172 的真实观测已经到手了。
    # 这叫滚动单步预测。若要求一口气预测未来 29 步，就不能这样使用中途的观测。
    # 用整数计算切分点，避免 int(180 * 0.70) 因浮点误差只得到 125。
    train_end = len(y) * 70 // 100
    val_end = len(y) * 85 // 100
    if not 0 < train_end < val_end < len(y):
        raise ValueError("窗口太长，剩余样本无法分出非空的训练、验证和测试集。")

    # 同一个 SOH 序列既作输入又作标签，因此统一用训练期观测的最小值和极差。
    # X_scaled = (X - low) / span。若未来值低于训练最小值，缩放后会为负数。
    # 不要为了让它落在 [0, 1] 就重新用测试集求最小值，那相当于提前看未来。
    train_observations = sequence[:window_size + train_end]
    low = train_observations.min()
    span = train_observations.max() - low
    if span.item() == 0:
        raise ValueError("训练期的值全部相同，极差为 0，无法做此处的归一化。")
    return X, y, train_end, val_end, low, span


# ============================================================
# 第 3 步　从一段历史得到一个预测值
# ============================================================
class SOHPredictionLSTM(nn.Module):
    def __init__(self):
        super().__init__()
        # 这里堆叠 2 层 LSTM，让上层继续读下层的输出。
        self.lstm = nn.LSTM(input_size=1, hidden_size=32, num_layers=2, batch_first=True)
        self.fc = nn.Sequential(nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, 1))

    def forward(self, x):
        output, _ = self.lstm(x)           # [B, 10, 1] -> [B, 10, 32]
        last_output = output[:, -1, :]     # 从每个样本取最后一个时间步，得到 [B, 32]
        # 这里预测归一化后的值，可能小于 0。末层保留线性输出，避免裁掉这部分。
        return self.fc(last_output).squeeze(-1)  # [B, 1] -> [B]


# ============================================================
# 第 4 步　训练与验证
# ============================================================
def train_model(model, X_train, y_train, X_val, y_val, epochs=120, patience=20):
    # TensorDataset 保证同一个样本的 X 和 y 一起移动。
    # 我们只打乱已经分好的训练窗口。每个窗口内部的先后顺序没有变，
    # 每个窗口前向计算都从新的初始状态开始，不把上一个窗口的记忆传过来。
    loader = DataLoader(TensorDataset(X_train, y_train), batch_size=16, shuffle=True)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    train_losses, val_losses = [], []
    best_loss = float("inf")
    best_state = None
    best_epoch = 0

    for epoch in range(1, epochs + 1):
        model.train()
        total = 0.0  # 每轮重新计数，否则画出的是从第 1 轮至今的累计均值。
        for x, y in loader:
            optimizer.zero_grad()
            prediction = model(x)
            assert prediction.shape == y.shape
            loss = criterion(prediction, y)
            loss.backward()
            optimizer.step()
            # loss 是这一批的平均数。尾批可能不足 16 条，先还原成总和再汇总。
            total += loss.item() * len(y)
        train_losses.append(total / len(y_train))

        model.eval()
        with torch.no_grad():
            val_loss = criterion(model(X_val), y_val).item()
        if not np.isfinite(val_loss):
            raise FloatingPointError("验证损失出现非有限值，请检查数据和学习率。")
        val_losses.append(val_loss)
        if epoch == 1 or epoch % 10 == 0:
            print(f"第 {epoch:3d} 轮　训练 MSE {train_losses[-1]:.6f}　验证 MSE {val_loss:.6f}")

        # 把验证集理解成平时的模拟考。选哪一轮只能看模拟考成绩。
        # 深拷贝留住当时的权重，后面的参数更新就不会改掉这份记录。
        if val_loss < best_loss:
            best_loss = val_loss
            best_state = deepcopy(model.state_dict())
            best_epoch = epoch
        elif epoch - best_epoch >= patience:
            print(f"连续 {patience} 轮验证误差没有改善，第 {epoch} 轮早停。")
            break

    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        restored = criterion(model(X_val), y_val).item()
        assert np.isclose(restored, min(val_losses)), "恢复后的验证损失与最佳轮不一致"
    print(f"恢复第 {best_epoch} 轮的参数，验证 MSE 为 {restored:.6f}。")
    return train_losses, val_losses, best_epoch


# ============================================================
# 第 5 步　回到原来的 SOH 尺度，和简单基线公平比较
# ============================================================
def metrics(actual, predicted):
    if actual.ndim != 1 or actual.shape != predicted.shape or not actual.numel():
        raise ValueError("真实值和预测值必须是一一对应的非空向量。")
    if not torch.isfinite(predicted).all() or not torch.isfinite(actual).all():
        raise ValueError("评估数据包含非有限值。")
    if (actual == 0).any():
        raise ValueError("真实值包含 0，不能直接计算 MAPE。")
    error = predicted - actual
    mae = error.abs().mean().item()              # 平均偏离多少，单位与 SOH 一致
    rmse = error.square().mean().sqrt().item()    # 大偏差的影响更大
    mape = (error / actual).abs().mean().item() * 100  # 误差相对真实值的百分比
    return mae, rmse, mape


# ============================================================
# 第 6 步　把训练过程和测试结果画出来
# ============================================================
def plot_results(folder, history, cycles, actual, prediction, baseline):
    import matplotlib
    matplotlib.use("Agg")  # 只保存图片。没有桌面的服务器也可以运行。
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    # 缺少中文字体时自动改用英文图注，避免生成满屏方框。
    available = {f.name for f in font_manager.fontManager.ttflist}
    names = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "SimHei", "WenQuanYi Micro Hei"]
    font = next((name for name in names if name in available), None)
    plt.rcParams["font.family"] = font or "DejaVu Sans"
    plt.rcParams["axes.unicode_minus"] = False

    train, val, best = history
    epochs = range(1, len(train) + 1)
    ink, teal, orange = "#17373c", "#00766d", "#c55227"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.8, 4.8), width_ratios=[1, 1.55])
    fig.subplots_adjust(left=.075, right=.98, bottom=.16, top=.69, wspace=.24)
    fig.text(.046, .89, "电池健康状态  /  滚动单步预测" if font else "Battery health  /  Rolling one-step forecast",
             fontsize=19, color=ink, weight="bold")
    fig.text(.047, .81, "模拟数据    ·    左图按轮次选择模型    /    右图在同一组测试周期上比较" if font
             else "Synthetic data    /    Model selection and held-out predictions", color=teal, fontsize=11)
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=ink)
        ax.grid(axis="y", color="#dce4e1")
        ax.set_axisbelow(True)

    # 对数轴便于同时看到初期的大损失和后期的小变化。
    left.semilogy(epochs, train, color=teal, label="训练" if font else "Train")
    left.semilogy(epochs, val, color=orange, label="验证" if font else "Validation")
    left.axvline(best, color=ink, linestyle=":", label=f"选中第 {best} 轮" if font else f"Best epoch {best}")
    left.set_xlabel("训练轮次" if font else "Epoch", labelpad=8)
    left.set_ylabel("MSE", labelpad=6)
    right.plot(cycles, actual * 100, ".-", color=ink, lw=2, label="真实观测" if font else "Observed")
    right.plot(cycles, baseline * 100, "--", color=orange, label="沿用上次" if font else "Last value")
    right.plot(cycles, prediction * 100, color=teal, lw=2, label="LSTM")
    right.set_xlabel("目标循环编号" if font else "Target cycle", labelpad=8)
    right.set_ylabel("SOH (%)", labelpad=5)
    for ax in (left, right):
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3, frameon=False,
                  fontsize=9, borderaxespad=0, handlelength=1.5, columnspacing=1.2)
    fig.savefig(folder / "forecast.png", dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="用 LSTM 对模拟 SOH 做滚动单步预测。")
    parser.add_argument("--window", type=int, default=10, help="用过去多少个时间点预测下一次")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "runs")
    args = parser.parse_args()
    if not 1 <= args.window <= 196:
        parser.error("窗口长度应在 1 到 196 之间，给训练、验证和测试留出样本。")
    torch.manual_seed(42)
    torch.set_num_threads(1)
    sequence = generate_soh_data()
    X, y, a, b, low, span = prepare_data(sequence, args.window)
    print(f"原始记录 {len(sequence)} 条，窗口 {args.window}，带标签样本 {len(y)} 条。")
    print(f"训练 {a} 条，验证 {b-a} 条，测试 {len(y)-b} 条。")
    print(f"训练期 SOH 最小值 {low:.4f}，最大值 {low+span:.4f}。")
    X_scaled = ((X - low) / span).unsqueeze(-1)
    y_scaled = (y - low) / span
    print("输入形状", X_scaled.shape, "  维度依次是样本、时间步、特征。")

    model = SOHPredictionLSTM()
    history = train_model(model, X_scaled[:a], y_scaled[:a], X_scaled[a:b], y_scaled[a:b])

    # 训练函数到此都没有接收测试集。现在用同一组测试窗口比较两种方法。
    with torch.no_grad():
        prediction = model(X_scaled[b:]) * span + low  # 正好是归一化的逆运算
    actual = y[b:]
    baseline = X[b:, -1]  # 每个窗口最后一个已经知道的数
    cycles = np.arange(args.window + b + 1, len(sequence) + 1)
    assert len(cycles) == len(actual)
    print(f"\n测试集从第 {cycles[0]} 次到第 {cycles[-1]} 次。")
    for name, values in [("沿用上次", baseline), ("LSTM", prediction)]:
        mae, rmse, mape = metrics(actual, values)
        print(f"{name}　MAE {mae:.6f}　RMSE {rmse:.6f}　MAPE {mape:.2f}%")
    print("看 MAE 时，0.01 表示平均相差 1 个百分点。MAPE 是相对误差，含义不同。")

    # 每次运行创建新目录，避免覆盖上一次运行的结果。
    args.output_dir.mkdir(parents=True, exist_ok=True)
    folder = Path(mkdtemp(prefix=f"window_{args.window}_", dir=args.output_dir))
    table = np.column_stack([cycles, actual.numpy(), baseline.numpy(), prediction.numpy()])
    np.savetxt(folder / "predictions.csv", table, fmt=["%d", "%.9f", "%.9f", "%.9f"],
               delimiter=",", header="cycle,observed,last_value,lstm", comments="")
    plot_results(folder, history, cycles, actual.numpy(), prediction.numpy(), baseline.numpy())
    print("结果目录", folder)


if __name__ == "__main__":
    main()
