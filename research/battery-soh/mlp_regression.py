"""
PyTorch 全连接网络回归与参数更新

分类（Classification）：
    - 输出：有限的类别（如0、1、2、3）
    - 例子：图片分类（猫/狗/鸟）、手机价格分类（4个区间）
    - 损失函数：CrossEntropyLoss
    - 输出层：传入原始分数，CrossEntropyLoss 内部计算 log_softmax 和负对数似然

回归（Regression）：
    - 输出：连续值（如0.85、0.72、0.93）
    - 例子：房价预测、电池SOH预测（0~1之间的数）
    - 损失函数：MSELoss 或 L1Loss
    - 输出层：这里使用线性输出

预测具体 SOH 时，每个样本只输出一个连续值。如果对这一个分数做 Softmax，结果会恒为 1。
"""

from copy import deepcopy
from math import isfinite

import torch
from torch import nn


# ============================================================
# 第 1 步　先对一个参数手算，再让 PyTorch 自动求导
# ============================================================
def explain_gradient():
    # 想象只有一个参数 w，预测值 = w × x。真正的神经网络也要做类似的事。
    # 这里 x=2，目标=1，初始 w=0.25，所以预测=0.5，平方误差=0.25。
    w = torch.tensor(0.25, requires_grad=True)
    prediction = w * 2
    loss = (prediction - 1) ** 2

    # 链式法则：损失对 w 的导数 = 2 × (预测值 - 目标值) × 输入 = -2。
    # backward() 沿着刚才的运算反向计算，把这个导数记到 w.grad。
    loss.backward()
    print(f"预测 {prediction.item():.2f}，损失 {loss.item():.2f}，梯度 {w.grad.item():.2f}")
    assert w.grad.item() == -2.0

    # 负梯度表示在当前位置把 w 往大调一点可以降低损失。
    # 这次手动做一次梯度下降。参数更新本身不用继续建立求导关系。
    with torch.no_grad():
        w -= 0.1 * w.grad
        new_loss = (w * 2 - 1) ** 2
    print(f"更新后 w={w.item():.2f}，损失降至 {new_loss.item():.2f}")


# ============================================================
# 第 2 步　搭建一个简单的回归神经网络
# ============================================================
class SimpleSOHModel(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        # Linear(3, 16) 对每行的 3 个特征做 16 组加权求和，并分别加偏置。
        self.linear1 = nn.Linear(input_dim, 16)
        self.linear2 = nn.Linear(16, 16)
        self.output = nn.Linear(16, 1)

    def forward(self, x):
        # ReLU 保留正数，把负数变成 0。若两层之间没有非线性，
        # 连续的两次线性变换加偏置仍可合并成一次，叠层就失去了这里的意义。
        x = torch.relu(self.linear1(x))   # [B, 3]  -> [B, 16]
        x = torch.relu(self.linear2(x))   # [B, 16] -> [B, 16]
        x = self.output(x)                # [B, 16] -> [B, 1]

        # y 的形状是 [B]。如果 [B, 1] 和 [B] 直接相减，会广播成 [B, B]！
        # squeeze(-1) 只去掉末尾的 1。哪怕只有 1 个样本，也会保留批量维。
        return x.squeeze(-1)


def main():
    torch.manual_seed(42)
    print("第 1 步　手算梯度与自动求导")
    explain_gradient()

    print("\n第 2 步　每一行有 3 个特征，标签只有 1 个数")
    # 沿用原笔记的五条模拟记录。三列只是示意特征，没有物理单位。
    # 这五行是五个独立样本，每行有自己的标签。
    x = torch.tensor([
        [3.2, 2.1, 1.5],
        [3.5, 2.3, 1.8],
        [2.8, 1.9, 1.3],
        [3.0, 2.0, 1.6],
        [3.3, 2.2, 1.7],
    ], dtype=torch.float32)
    y = torch.tensor([0.85, 0.92, 0.78, 0.81, 0.88])
    X_train, y_train = x[:4], y[:4]
    X_val, y_val = x[4:], y[4:]  # x[4:] 有形状 [1, 3]，x[4] 只有 [3]。
    model = SimpleSOHModel(input_dim=3)
    print("输入", x.shape, "标签", y.shape, "单条预测", model(X_val).shape)
    assert model(X_val).shape == y_val.shape == (1,)

    # MSELoss 是误差平方后取平均，大误差会受到更重的惩罚。
    # 换成 nn.L1Loss() 就是误差绝对值取平均，和给参数加 L1 正则是两件事。
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    best_loss = float("inf")
    best_state = None
    best_epoch = 0

    print("\n第 3 步　观察训练误差和验证误差")
    for epoch in range(1, 101):
        # 一轮 epoch 表示把训练集过一遍。这次只有 4 条，整批送进去。
        model.train()
        optimizer.zero_grad()           # ① 清除上次的梯度，PyTorch 默认会累加
        y_pred = model(X_train)          # ② 前向传播，算出 4 个预测
        assert y_pred.shape == y_train.shape
        loss = criterion(y_pred, y_train)  # ③ 用一个标量概括这批样本的误差
        loss.backward()                 # ④ 求出每个可训练参数的梯度
        optimizer.step()                # ⑤ Adam 根据梯度和历史状态更新参数

        # eval() 切换到评估模式，no_grad() 关闭梯度记录。两者作用不同。
        # 验证样本只用于挑选轮次，不拿它反向传播。
        model.eval()
        with torch.no_grad():
            val_loss = criterion(model(X_val), y_val).item()
        if not isfinite(loss.item()) or not isfinite(val_loss):
            raise FloatingPointError("训练或验证损失异常，请检查输入和学习率。")
        if val_loss < best_loss:
            best_loss = val_loss
            best_epoch = epoch
            # 要留住这一轮的数值。只复制字典，里面的张量可能随训练继续变化。
            best_state = deepcopy(model.state_dict())
        if epoch == 1 or epoch % 20 == 0:
            print(f"第 {epoch:3d} 轮　更新前训练 MSE {loss.item():.6f}　更新后验证 MSE {val_loss:.6f}")

    print("\n第 4 步　取回验证误差最低的一轮")
    model.load_state_dict(best_state)
    with torch.no_grad():
        pred = model(X_val)
        assert abs(criterion(pred, y_val).item() - best_loss) < 1e-7
    print(f"选中第 {best_epoch} 轮。第 5 条的目标 {y_val.item():.2f}，预测 {pred.item():.4f}")
    print("这条样本参与了选模，不能拿它当独立测试成绩。只有 5 条数据，也不能证明模型可靠。")


if __name__ == "__main__":
    main()
