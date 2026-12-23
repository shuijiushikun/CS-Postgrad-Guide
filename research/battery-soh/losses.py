"""Physical consistency and domain adaptation losses."""

from __future__ import annotations

import numpy as np

try:
    import torch
    import torch.nn as nn
except ImportError as exc:  # pragma: no cover - import guidance
    raise ImportError("torch is required for losses. Run: pip install -r requirements.txt") from exc


def monotonic_loss(predictions, cycles=None):
    """Penalize SOH increases in the given batch order.

    Source batteries share cycle numbers, so sorting globally by cycle would mix
    different batteries. Training keeps physics batches unshuffled; the batch
    order is therefore the safest lightweight approximation.
    """
    # 调用方每次只传同一块电池按循环编号排序的预测值。
    pred = predictions.reshape(-1)
    if pred.numel() < 2:
        return pred.new_tensor(0.0)
    return torch.relu(pred[1:] - pred[:-1]).mean()


def double_exponential_np(cycles, a, b, c, d):
    return a * np.exp(b * cycles) + c * np.exp(d * cycles)


def fit_double_exponential(cycles, soh):
    """Fit SOH = a*exp(b*t)+c*exp(d*t), with a safe fallback."""
    cycles = np.asarray(cycles, dtype=float).reshape(-1)
    soh = np.asarray(soh, dtype=float).reshape(-1)
    if len(cycles) < 5:
        return (0.96, -0.003, 0.04, -0.05)

    try:
        from scipy.optimize import curve_fit

        popt, _ = curve_fit(
            double_exponential_np,
            cycles,
            soh,
            p0=[0.95, -0.003, 0.05, -0.05],
            bounds=([0.0, -0.1, 0.0, -0.1], [1.2, 0.0, 0.3, 0.0]),
            maxfev=10000,
        )
        return tuple(float(x) for x in popt)
    except (ValueError, RuntimeError):
        import warnings
        warnings.warn("双指数拟合失败，回退到默认趋势参数。")
        return (0.96, -0.003, 0.04, -0.05)


def double_exponential_torch(cycles, params):
    a, b, c, d = [float(x) for x in params]
    cycles = cycles.float()
    return a * torch.exp(b * cycles) + c * torch.exp(d * cycles)


class PhysicsLoss(nn.Module):
    """MSE plus optional monotonic and double-exponential guidance."""

    def __init__(self, lambda_mono=0.0, lambda_exp=0.0, exp_params=None):
        super().__init__()
        self.lambda_mono = float(lambda_mono)
        self.lambda_exp = float(lambda_exp)
        self.exp_params = exp_params or (0.96, -0.003, 0.04, -0.05)
        self.mse = nn.MSELoss()

    def forward(self, predictions, targets, cycles):
        data = self.mse(predictions, targets)
        mono = monotonic_loss(predictions, cycles) if self.lambda_mono > 0 else predictions.new_tensor(0.0)
        if self.lambda_exp > 0:
            exp_target = double_exponential_torch(cycles, self.exp_params).to(predictions.device)
            exp = self.mse(predictions, exp_target)
        else:
            exp = predictions.new_tensor(0.0)
        total = data + self.lambda_mono * mono + self.lambda_exp * exp
        return total, {"data_loss": data.detach(), "mono_loss": mono.detach(), "exp_loss": exp.detach()}


def rbf_kernel(X, Y, sigma):
    gamma = 1.0 / (2.0 * sigma**2)
    X_norm = (X**2).sum(dim=1, keepdim=True)
    Y_norm = (Y**2).sum(dim=1, keepdim=True)
    dist_sq = torch.clamp(X_norm + Y_norm.T - 2.0 * X @ Y.T, min=0.0)
    return torch.exp(-gamma * dist_sq)


class MultiKernelMMD(nn.Module):
    """Multi-kernel maximum mean discrepancy."""

    def __init__(self, sigma_list=(1, 5, 10)):
        super().__init__()
        self.sigma_list = tuple(float(s) for s in sigma_list)

    def forward(self, source_features, target_features):
        ns = source_features.shape[0]
        nt = target_features.shape[0]
        if ns < 2 or nt < 2:
            return source_features.new_tensor(0.0)

        total = source_features.new_tensor(0.0)
        for sigma in self.sigma_list:
            k_ss = rbf_kernel(source_features, source_features, sigma)
            k_tt = rbf_kernel(target_features, target_features, sigma)
            k_st = rbf_kernel(source_features, target_features, sigma)
            mmd = (k_ss.sum() - torch.trace(k_ss)) / (ns * (ns - 1))
            mmd = mmd + (k_tt.sum() - torch.trace(k_tt)) / (nt * (nt - 1))
            mmd = mmd - 2.0 * k_st.mean()
            total = total + mmd
        return total / len(self.sigma_list)
