# ============================================== #
# @Author: Fantasy_Silence                       #
# @Time: 2026-01-16                              #
# @IDE: Visual Studio Code & PyCharm             #
# @Python: 3.9.7                                 #
# ============================================== #
# @Description: A simple BP neural network       #
# ============================================== #
import numpy as np

def relu(x):
    return np.maximum(0, x)

def relu_grad(x):
    return (x > 0).astype(x.dtype)

def mse_loss(y_pred, y_true):
    diff = y_pred - y_true
    return np.mean(diff * diff)

def rmse(y_pred, y_true):
    return np.sqrt(mse_loss(y_pred, y_true))

def mae(y_pred, y_true):
    return np.mean(np.abs(y_pred - y_true))

def r2(y_pred, y_true, eps=1e-12):
    y_mean = np.mean(y_true, axis=0, keepdims=True)
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - y_mean) ** 2)
    return 1.0 - ss_res / (ss_tot + eps)


class TwoLayerNetRegressor:
    
    """
    两层神经网络
    """
    
    def __init__(self, input_size, hidden_size, output_size=1, l2_lambda=0.0, seed=42):
        rng = np.random.default_rng(seed)
        self.params = {}
        self.l2_lambda = float(l2_lambda)

        # ------ He初始化方法，适用于ReLU激活函数 ------ #
        self.params["W1"] = (np.sqrt(2.0 / input_size) * rng.standard_normal((input_size, hidden_size))).astype(np.float32)
        self.params["b1"] = np.zeros(hidden_size, dtype=np.float32)
        self.params["W2"] = (np.sqrt(2.0 / hidden_size) * rng.standard_normal((hidden_size, output_size))).astype(np.float32)
        self.params["b2"] = np.zeros(output_size, dtype=np.float32)

    def predict(self, x):
        W1, b1 = self.params["W1"], self.params["b1"]
        W2, b2 = self.params["W2"], self.params["b2"]

        a1 = x @ W1 + b1
        z1 = relu(a1)
        y_hat = z1 @ W2 + b2 
        return y_hat

    def loss(self, x, t):
        y_hat = self.predict(x)
        base = mse_loss(y_hat, t)
        if self.l2_lambda > 0:
            W1, W2 = self.params["W1"], self.params["W2"]
            reg = 0.5 * self.l2_lambda * (np.sum(W1 * W1) + np.sum(W2 * W2))
            return base + reg
        return base

    def gradient(self, x, t):
        W1, b1 = self.params["W1"], self.params["b1"]
        W2, b2 = self.params["W2"], self.params["b2"]
        N = x.shape[0]

        # forward
        a1 = x @ W1 + b1
        z1 = relu(a1)
        y_hat = z1 @ W2 + b2

        # backward: 
        # ------ 第二层 ------ #
        dy = (2.0 / N) * (y_hat - t)          
        grads = {}
        grads["W2"] = z1.T @ dy               
        grads["b2"] = np.sum(dy, axis=0)      

        # ------ 第一层 ------ #
        dz1 = dy @ W2.T                       
        da1 = relu_grad(a1) * dz1             

        grads["W1"] = x.T @ da1               
        grads["b1"] = np.sum(da1, axis=0)     

        # L2
        if self.l2_lambda > 0:
            grads["W2"] += self.l2_lambda * W2
            grads["W1"] += self.l2_lambda * W1

        return grads
