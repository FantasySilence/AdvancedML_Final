# ============================================================ #
# @Author: Fantasy_Silence                                     #
# @Time: 2026-01-15                                            #
# @IDE: Visual Studio Code & PyCharm                           #
# @Python: 3.9.7                                               #
# ============================================================ #
# @Description: CNN encoder for encoding the intensity map     #
# ============================================================ #
import numpy as np
from src.module.models.utils.cnnUtils import *


class ReLU:

    """
    ReLU激活函数
    """

    def __init__(self):
        self.mask = None

    def forward(self, x):
        self.mask = (x <= 0)
        out = x.copy()
        out[self.mask] = 0
        return out

    def backward(self, dout):
        dout = dout.copy()
        dout[self.mask] = 0
        return dout

class Affine:

    """
    全连接层
    """

    def __init__(self, W, b):
        self.W = W
        self.b = b
        self.x = None
        self.dW = None
        self.db = None

    def forward(self, x):
        self.x = x
        return x @ self.W + self.b

    def backward(self, dout):
        self.db = np.sum(dout, axis=0)
        self.dW = self.x.T @ dout
        dx = dout @ self.W.T
        return dx

class MaxPooling:

    """
    2D MaxPool (N,C,H,W) -> (N,C,out_h,out_w)
    """

    def __init__(self, pool_h=2, pool_w=2, stride=2, pad=0):
        self.pool_h = pool_h
        self.pool_w = pool_w
        self.stride = stride
        self.pad = pad

        self.x = None
        self.arg_max = None
        self.col = None
        self.col_arg = None
        self.out_h = None
        self.out_w = None
        self.C = None

    def forward(self, x):
        N, C, H, W = x.shape
        out_h = 1 + (H + 2*self.pad - self.pool_h) // self.stride
        out_w = 1 + (W + 2*self.pad - self.pool_w) // self.stride
        self.out_h, self.out_w, self.C = out_h, out_w, C
        self.x = x

        col = im2col(x, self.pool_h, self.pool_w, self.stride, self.pad)
        col = col.reshape(-1, self.pool_h * self.pool_w)                  
        arg_max = np.argmax(col, axis=1)
        out = np.max(col, axis=1)

        out = out.reshape(N, out_h, out_w, C).transpose(0, 3, 1, 2)

        self.arg_max = arg_max
        self.col = col
        return out

    def backward(self, dout):
        N, C, out_h, out_w = dout.shape
        dout = dout.transpose(0, 2, 3, 1).reshape(-1)  # (N*out_h*out_w*C,)

        dmax = np.zeros_like(self.col)
        dmax[np.arange(self.arg_max.size), self.arg_max] = dout
        dmax = dmax.reshape(-1, C * self.pool_h * self.pool_w)

        dx = col2im(dmax, self.x.shape, self.pool_h, self.pool_w, self.stride, self.pad)
        return dx

class GlobalAvgPool:
    def __init__(self):
        self.x_shape = None

    def forward(self, x):
        # x: (N,C,H,W) -> (N,C)
        self.x_shape = x.shape
        return x.mean(axis=(2, 3))

    def backward(self, dout):
        # dout: (N,C) -> (N,C,H,W)，均匀分配
        N, C, H, W = self.x_shape
        dx = dout[:, :, None, None] / (H * W)
        dx = np.broadcast_to(dx, (N, C, H, W)).copy()
        return dx

class Convolution:
    def __init__(self, W, b, stride=1, pad=0):
        self.W = W
        self.b = b
        self.stride = stride
        self.pad = pad
        
        # 中间数据(backward时使用）
        self.x = None   
        self.col = None
        self.col_W = None
        
        # 权重和偏置参数的梯度
        self.dW = None
        self.db = None

    def forward(self, x):
        FN, C, FH, FW = self.W.shape
        N, C, H, W = x.shape
        out_h = 1 + int((H + 2*self.pad - FH) / self.stride)
        out_w = 1 + int((W + 2*self.pad - FW) / self.stride)

        col = im2col(x, FH, FW, self.stride, self.pad)
        col_W = self.W.reshape(FN, -1).T

        out = np.dot(col, col_W) + self.b
        out = out.reshape(N, out_h, out_w, -1).transpose(0, 3, 1, 2)

        self.x = x
        self.col = col
        self.col_W = col_W

        return out

    def backward(self, dout):
        FN, C, FH, FW = self.W.shape
        dout = dout.transpose(0,2,3,1).reshape(-1, FN)

        self.db = np.sum(dout, axis=0)
        self.dW = np.dot(self.col.T, dout)
        self.dW = self.dW.transpose(1, 0).reshape(FN, C, FH, FW)

        dcol = np.dot(dout, self.col_W.T)
        dx = col2im(dcol, self.x.shape, FH, FW, self.stride, self.pad)

        return dx

class CNNEncoder:

    """
    输入:  (N, 5, 21, 21)
    输出:  (N, embedding_dim)  (默认 32)

    网络结构：
    Conv1(3×3, pad=1, stride=1)：5→16，得到U1，大小为(N, 16, 21, 21)

    Conv2(3×3, pad=1, stride=1)：16→32，得到U2，大小为(N, 32, 21, 21)

    Pool(2×2, stride=2)：32→32，得到U3，大小为(N, 32, 10, 10)

    Conv3(3×3, pad=1, stride=1)：32→64，得到U4，大小为(N, 64, 10, 10)

    GAP：(N,64,10,10)→(N,64)
    
    FC：(N,64)→(N,embedding_dim)
    """

    def __init__(self, in_channels=5, embedding_dim=32, rng_seed=42):
        rng = np.random.default_rng(rng_seed)

        # He 初始化(ReLU 常用）
        def he(shape, fan_in):
            return (np.sqrt(2.0 / fan_in) * rng.standard_normal(shape)).astype(np.float32)

        # Conv1: 5 -> 16
        W1 = he((16, in_channels, 3, 3), fan_in=in_channels*3*3)
        b1 = np.zeros(16, dtype=np.float32)
        self.conv1 = Convolution(W1, b1, stride=1, pad=1)
        self.relu1 = ReLU()

        # Conv2: 16 -> 32
        W2 = he((32, 16, 3, 3), fan_in=16*3*3)
        b2 = np.zeros(32, dtype=np.float32)
        self.conv2 = Convolution(W2, b2, stride=1, pad=1)
        self.relu2 = ReLU()

        # Pool: 2x2 stride2
        self.pool = MaxPooling(pool_h=2, pool_w=2, stride=2, pad=0)

        # Conv3: 32 -> 64
        W3 = he((64, 32, 3, 3), fan_in=32*3*3)
        b3 = np.zeros(64, dtype=np.float32)
        self.conv3 = Convolution(W3, b3, stride=1, pad=1)
        self.relu3 = ReLU()

        # GAP: (N,64,10,10)->(N,64)
        self.gap = GlobalAvgPool()

        self.embedding_dim = embedding_dim

        # 64 -> embedding_dim
        W4 = he((64, embedding_dim), fan_in=64)
        b4 = np.zeros(embedding_dim, dtype=np.float32)
        self.fc = Affine(W4, b4)

    def forward(self, x):

        # x: (N,C,H,W)
        out = self.conv1.forward(x)
        out = self.relu1.forward(out)

        out = self.conv2.forward(out)
        out = self.relu2.forward(out)
        out = self.pool.forward(out)

        out = self.conv3.forward(out)
        out = self.relu3.forward(out)

        out = self.gap.forward(out)  # (N,64)
        out = self.fc.forward(out)  # (N,embedding_dim)

        return out

    def backward(self, dout):

        dout = self.fc.backward(dout)
        dout = self.gap.backward(dout)

        dout = self.relu3.backward(dout)
        dout = self.conv3.backward(dout)
        dout = self.pool.backward(dout)

        dout = self.relu2.backward(dout)
        dout = self.conv2.backward(dout)

        dout = self.relu1.backward(dout)
        dx = self.conv1.backward(dout)

        return dx

    def params_and_grads(self):
        params = {
            "cW1": self.conv1.W, "cb1": self.conv1.b,
            "cW2": self.conv2.W, "cb2": self.conv2.b,
            "cW3": self.conv3.W, "cb3": self.conv3.b,
        }
        grads = {
            "cW1": self.conv1.dW, "cb1": self.conv1.db,
            "cW2": self.conv2.dW, "cb2": self.conv2.db,
            "cW3": self.conv3.dW, "cb3": self.conv3.db,
        }
        params["cW4"] = self.fc.W
        params["cb4"] = self.fc.b
        grads["cW4"] = self.fc.dW
        grads["cb4"] = self.fc.db
        return params, grads
