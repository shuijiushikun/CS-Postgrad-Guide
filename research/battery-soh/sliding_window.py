"""
SOH 滑动窗口与张量形状

假设你在记录每天的体重：
    第1天: 100斤
    第2天: 99斤
    第3天: 98斤
    第4天: 97斤
    第5天: 96斤
    ...体重在慢慢下降

问题：你想预测明天的体重，怎么做？

方法：看最近几天的体重变化趋势
    最近5天: [100, 99, 98, 97, 96] -> 明天可能是 95斤

我们有一串数据：[1, 2, 3, 4, 5, 6, 7, 8]
窗口大小 = 3 （看前3个，预测下1个）

滑窗过程：
    第1个窗口: [1, 2, 3] -> 预测 -> 4
    第2个窗口: [2, 3, 4] -> 预测 -> 5
    第3个窗口: [3, 4, 5] -> 预测 -> 6
    第4个窗口: [4, 5, 6] -> 预测 -> 7
    第5个窗口: [5, 6, 7] -> 预测 -> 8

SOH = 当前可用容量 / 参考容量。0.92 表示参考容量的 92%。
"""

import torch


# ============================================================
# 第 1 步　准备一串有先后顺序的数字
# ============================================================
SOH = [
    1.00, 0.98, 0.96, 0.95, 0.93, 0.92, 0.90, 0.88,
    0.87, 0.85, 0.84, 0.82, 0.80, 0.79, 0.77, 0.75,
]


def create_sliding_window_data(sequence, window_size):
    """一条序列进来，返回 X（每行一段历史）和 y（每行对应的下一次观测）。"""
    # torch.as_tensor 把 Python 列表转换为张量，float32 表示用单精度浮点数。
    # 这里一次只接收一块电池。把不同电池首尾接起来，窗口会跨过电池边界。
    sequence = torch.as_tensor(sequence, dtype=torch.float32)
    if sequence.ndim != 1 or not torch.isfinite(sequence).all():
        raise ValueError("请输入一条一维序列，每次观测都应是有限数值。")
    if type(window_size) is not int or not 1 <= window_size < len(sequence):
        raise ValueError("窗口长度应为正整数，并且至少要给目标留一个时间点。")

    # ============================================================
    # 第 2 步　每取一个窗口，同时取出紧跟它的目标
    # ============================================================
    X, y = [], []
    # 我能滑几次？16 个数，窗口长 5，共 16 - 5 = 11 个样本。
    # range(11) 最后一个 i 是 10。它取下标 10 到 14，目标是下标 15。
    # 再往右滑一次，虽然还能取到 5 个数，却找不到下一个数作标签了。
    for i in range(len(sequence) - window_size):
        stop = i + window_size
        # 切片左闭右开。i=0 时，sequence[0:5] 正好取下标 0、1、2、3、4。
        window = sequence[i:stop]
        # 最容易写错的一行！stop 是窗口之外的第一个位置。
        # 如果写 stop-1，就等于把想预测的答案放进了输入里。
        target = sequence[stop]
        X.append(window)
        y.append(target)

    # stack 会增加一条轴。把 11 个长度为 5 的向量逐行摞起来，就是 [11, 5]。
    # 如果用 cat 直接首尾拼起来，会得到 [55]，样本的边界就看不出来了。
    return torch.stack(X), torch.stack(y)


def main():
    print("第 1 步　张量有几维？")
    sequence = torch.tensor(SOH, dtype=torch.float32)
    # 张量（Tensor）可以先理解成带有形状和数据类型的多维数组。
    # 只看第一个数，这是标量，形状是 []。把 16 个数排成一列记录，
    # 这是向量，形状是 [16]。把它们每 4 个排一行，就成了一张 [4, 4] 的表。
    # reshape 只重新排版。相邻两行之间没有重叠，不能代替后面的滑窗。
    print("一个数", sequence[0].shape, "  一串数", sequence.shape)
    print("重排为 4 行 4 列\n", sequence.reshape(4, 4))
    print("原始记录", sequence)
    print("形状", sequence.shape, "　类型", sequence.dtype)
    print(f"第一次观测 {sequence[0]:.2f}，最后一次 {sequence[-1]:.2f}")
    print(f"前五次的均值 {sequence[:5].mean():.3f}")

    print("\n第 2 步　用前 5 次预测下一次")
    X, y = create_sliding_window_data(sequence, window_size=5)
    for i, (window, target) in enumerate(zip(X, y)):
        values = ", ".join(f"{v:.2f}" for v in window)
        print(f"样本 {i+1:2d}　[{values}]  ->  第 {i+6:2d} 次的 SOH 为 {target:.2f}")

    # 三个很值得保留的检查：样本数、第一条标签、最后一条标签。
    assert X.shape == (11, 5) and y.shape == (11,)
    assert torch.equal(X[0], sequence[:5]) and y[0] == sequence[5]
    assert torch.equal(X[-1], sequence[-6:-1]) and y[-1] == sequence[-1]

    print("\n第 3 步　从二维到三维")
    # 一个时间点只记录 SOH，所以特征数是 1。unsqueeze(-1) 在末尾补这一维。
    # 它没有补数据。如果以后再加电压和温度，就要真的准备三列观测。
    X_lstm = X.unsqueeze(-1)
    assert X_lstm.shape == (11, 5, 1)
    print("X 的形状", X.shape, "  y 的形状", y.shape)
    print("给 LSTM 的输入", X_lstm.shape, "  含义是 [样本数, 时间步, 特征数]")
    print(f"样本 1 的第 5 步 {X_lstm[0, 4, 0]:.2f}，它要预测 {y[0]:.2f}")

    print("\n第 4 步　把窗口改成 3")
    X3, y3 = create_sliding_window_data(sequence, 3)
    print(f"一共 {len(X3)} 个样本。第一条输入 {X3[0]}，目标 {y3[0]:.2f}")


if __name__ == "__main__":
    main()
