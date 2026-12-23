"""
单向 LSTM 的门控、批处理与参数量

类比：你在看一本很长的书，需要记住重要情节

遗忘门：
    - 问：之前记住的情节，哪些现在不重要了？
    - 答案：把不重要的忘掉

输入门：
    - 问：当前读到的内容，哪些是重要的？
    - 答案：把重要的记住

输出门：
    - 问：根据之前记住的内容，现在应该输出什么？
    - 答案：输出相关的信息

滑窗大小 = 5，意味着：
    用前5个时间点的数据，预测下一个时间点

滑窗后的样本：
    样本1: [1.00, 0.98, 0.96, 0.95, 0.93] -> 预测0.92
    样本2: [0.98, 0.96, 0.95, 0.93, 0.92] -> 预测0.90
    样本3: [0.96, 0.95, 0.93, 0.92, 0.90] -> 预测0.88
    ... 共11个样本

门的值介于 0 和 1 之间，可以只保留一部分信息。候选内容 g 决定可以写入什么，输入门控制写多少。
"""

import torch
from torch import nn
from torch.nn import functional as F


# ============================================================
# 第 1 步　把熟悉的窗口送进循环神经网络
# ============================================================
def make_batch(window_size=5):
    sequence = torch.tensor([
        1.00, 0.98, 0.96, 0.95, 0.93, 0.92, 0.90, 0.88,
        0.87, 0.85, 0.84, 0.82, 0.80, 0.79, 0.77, 0.75,
    ])
    # 与 sliding_window.py 里的 for 循环等价。这里一次取 6 个，前 5 个作输入，末尾 1 个作标签。
    # unfold(维度, 每次取几个数, 滑动步长)，结果是 [11, 6]。
    if not 1 <= window_size < len(sequence):
        raise ValueError("至少需要一个输入和一个目标。")
    windows = sequence.unfold(0, window_size + 1, 1)
    X = windows[:, :-1].unsqueeze(-1)       # 默认 [11, 5] -> [11, 5, 1]
    y = windows[:, -1]                      # 默认 [11]
    return X, y


class SimpleLSTMModel(nn.Module):
    def __init__(self, input_size=1, hidden_size=16, num_layers=1):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        # 这里使用单向 LSTM，所有样本的有效长度都相同。
        output, (hidden, cell) = self.lstm(x)
        # output 记录顶层每个时间步的输出，形状是 [11, 5, 16]。
        # 第一个冒号表示“所有样本”，-1 表示“最后一步”，最后的冒号表示“全部特征”。
        # output[-1] 会取最后一个样本，和我们要的东西不同。
        last_output = output[:, -1, :]      # [11, 16]
        return self.fc(last_output).squeeze(-1)  # [11, 16] -> [11, 1] -> [11]


# ============================================================
# 第 2 步　把 nn.LSTM 内部的一个时间步展开
# ============================================================
def one_step(layer, x, h_old, c_old):
    """只演示单向 LSTM 的第一层。直接复用它的参数，不另建一套随机权重。"""
    # 普通 RNN 把当前输入 x 和上一步隐藏状态 h_old 变换后相加，再过 tanh。
    # LSTM 同时算四组，PyTorch 把它们按 i、f、g、o 的顺序存在一起。
    # F.linear(x, W, b) 计算 x @ W.T + b。下面两项形状都是 [B, 4H]。
    from_input = F.linear(x, layer.weight_ih_l0, layer.bias_ih_l0)
    from_history = F.linear(h_old, layer.weight_hh_l0, layer.bias_hh_l0)
    i, f, g, o = (from_input + from_history).chunk(4, dim=1)

    # sigmoid 像一个连续的开关，tanh 让候选内容可以取正值也可以取负值。
    i = torch.sigmoid(i)
    f = torch.sigmoid(f)
    g = torch.tanh(g)
    o = torch.sigmoid(o)

    # * 在这里是逐元素相乘。先决定旧记忆留多少，再加上本次想写进去的内容。
    c_new = f * c_old + i * g
    h_new = o * torch.tanh(c_new)
    return h_new, c_new


def main():
    torch.manual_seed(42)
    torch.set_num_threads(1)
    X, y = make_batch(window_size=5)
    print("第 1 步　一个样本有几个时间点？一个时间点有几个特征？")
    print("第一个窗口", X[0, :, 0], f"  目标 {y[0]:.2f}")
    print("批次在前", X.shape, "  时间在前", X.transpose(0, 1).shape)
    # 这里采用 batch_first=False，输入是 [时间步, 批大小, 特征数]。
    # 改用 True 只换了排列方式，样本、时间步和特征的含义都没变。
    B, T, D = X.shape
    H = 16
    rnn = nn.RNN(D, H, batch_first=True)
    model = SimpleLSTMModel(input_size=D, hidden_size=H)

    print("\n第 2 步　对照两种循环网络的输出")
    with torch.no_grad():
        # 先观察三种激活函数怎样处理相同的输入。ReLU 会丢掉负数，
        # sigmoid 能表示“保留比例”，tanh 则能表达正负两种方向的候选内容。
        numbers = torch.tensor([-2., 0., 2.])
        print("输入", numbers)
        print("ReLU", torch.relu(numbers), "sigmoid", torch.sigmoid(numbers), "tanh", torch.tanh(numbers))
        rnn_out, rnn_h = rnn(X)
        # 普通 RNN 的“记忆”体现在哪里？把上一步 h 放回下一步的计算。
        # 第一步还没有读过任何数字，从全零状态出发。5 步共用同一套参数。
        h = torch.zeros(B, H)
        for t in range(T):
            new_info = F.linear(X[:, t, :], rnn.weight_ih_l0, rnn.bias_ih_l0)
            old_info = F.linear(h, rnn.weight_hh_l0, rnn.bias_hh_l0)
            h = torch.tanh(new_info + old_info)
        torch.testing.assert_close(h, rnn_h[0], atol=1e-6, rtol=1e-5)
        output, (hidden, cell) = model.lstm(X)
        print("普通 RNN 的输出和最后隐藏状态", rnn_out.shape, rnn_h.shape)
        print("LSTM 的输出、最后隐藏状态和记忆状态", output.shape, hidden.shape, cell.shape)
        # batch_first=True 不改变 hidden 和 cell 的排列。
        # 它们第一维表示 层数 × 方向数。这里 1 层、1 个方向，所以是 [1, 11, 16]。
        assert hidden.shape == cell.shape == (1, B, H)
        torch.testing.assert_close(output[:, -1, :], hidden[0])

        print(f"\n第 3 步　逐步计算 LSTM 的门控，共 {T} 步")
        h = torch.zeros(B, H)
        c = torch.zeros(B, H)
        for t in range(T):
            # t=0 时取到的是 11 个样本各自的第一个数。每个样本有自己的 h 和 c。
            h, c = one_step(model.lstm, X[:, t, :], h, c)
            torch.testing.assert_close(h, output[:, t, :], atol=1e-6, rtol=1e-5)
            print(f"第 {t+1} 步　样本 1 的输入 {X[0,t,0]:.2f}　h 的第 1 项 {h[0,0]:+.5f}　c 的第 1 项 {c[0,0]:+.5f}")
        torch.testing.assert_close(c, cell[0], atol=1e-6, rtol=1e-5)
        print("逐步计算得到的隐藏状态和最终记忆状态，与 nn.LSTM 一致。")

        # 取一个样本单独算，再一次算全部样本。批处理不会把不同窗口的记忆混起来。
        single = model(X[:1])
        together = model(X)
        assert single.shape == (1,) and together.shape == y.shape
        torch.testing.assert_close(single, together[:1])

    print("\n第 4 步　LSTM 参数量统计")
    # 一组有输入权重 H×D、循环权重 H×H，以及两套长度 H 的偏置。
    # 三个门加上一组候选内容，一共四组。所有时间步都复用这套参数。
    # 以下手算限单层、单向、有偏置、无投影。输出层另有 H 个权重和 1 个偏置。
    recurrent = 4 * (H * D + H * H + 2 * H)
    readout = H + 1
    for name, parameter in model.named_parameters():
        print(f"{name:22s}  {str(list(parameter.shape)):12s}  {parameter.numel():4d} 个")
    total = sum(p.numel() for p in model.parameters())
    assert total == recurrent + readout
    print(f"LSTM {recurrent} + 全连接层 {readout} = {total} 个参数")

    print(f"\n第 5 步　把 {B} 个样本放在一批里训练")
    # 这 11 个窗口全部用于拟合。要评估预测能力，需像 lstm_forecast.py 那样留出未来时段。
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    for epoch in range(1, 61):
        optimizer.zero_grad()
        loss = F.mse_loss(model(X), y)
        loss.backward()
        optimizer.step()
        if epoch in (1, 20, 40, 60):
            print(f"第 {epoch:2d} 轮　训练 MSE {loss.item():.6f}")


if __name__ == "__main__":
    main()
