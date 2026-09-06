# ============================================================ #
# @Author: Fantasy_Silence                                     #
# @Time: 2026-01-17                                            #
# @IDE: Visual Studio Code & PyCharm                           #
# @Python: 3.9.7                                               #
# ============================================================ #
# @Description: GNN encoder for encoding the intensity map     #
# ============================================================ #
import numpy as np


class GraphAgg:

    def __init__(self, neighbors, weights):
        self.nei = neighbors
        self.w = weights
        self.X = None

    def forward(self, X):
        self.X = X
        N, K = self.nei.shape
        F = X.shape[1]
        out = np.zeros((N, F), dtype=X.dtype)
        for i in range(N):
            out[i] = (self.w[i, :, None] * X[self.nei[i]]).sum(axis=0)
        return out
    
    def backward(self, dout):
        dX = np.zeros_like(self.X)
        N, K = self.nei.shape
        for i in range(N):
            dX[self.nei[i]] += self.w[i, :, None] * dout[i, None, :]
        return dX

class GraphLayer:

    def __init__(self, neighbors, weights, fin, fout, seed=42):

        rng = np.random.default_rng(seed)
        self.agg = GraphAgg(neighbors, weights)
        self.Ws = (np.sqrt(2.0 / fin) * rng.standard_normal((fin, fout))).astype(np.float32)
        self.Wn = (np.sqrt(2.0 / fin) * rng.standard_normal((fin, fout))).astype(np.float32)
        self.b  = np.zeros(fout, dtype=np.float32)
        self.X = self.A = None
        self.mask = None
        self.dWs = self.dWn = self.db = None

    def forward(self, X):

        self.X = X
        A = self.agg.forward(X)
        self.A = A
        Z = X @ self.Ws + A @ self.Wn + self.b
        self.mask = (Z <= 0)
        H = Z.copy()
        H[self.mask] = 0
        return H

    def backward(self, dH):

        dZ = dH.copy()
        dZ[self.mask] = 0
        self.db  = np.sum(dZ, axis=0)
        self.dWs = self.X.T @ dZ
        self.dWn = self.A.T @ dZ
        dX_self = dZ @ self.Ws.T
        dA = dZ @ self.Wn.T
        dX_nei = self.agg.backward(dA)
        return dX_self + dX_nei

class GNNEncoder:

    def __init__(self, neighbors, weights, fin, hidden=64, fout=32, seed=7):
        self.l1 = GraphLayer(neighbors, weights, fin, hidden, seed=seed)
        self.l2 = GraphLayer(neighbors, weights, hidden, fout, seed=seed+1)

    def forward(self, X):
        H1 = self.l1.forward(X)
        H2 = self.l2.forward(H1)
        return H2

    def backward(self, dH2):
        dH1 = self.l2.backward(dH2)
        dX  = self.l1.backward(dH1)
        return dX

    def params_and_grads(self):
        params = {
            "gWs1": self.l1.Ws, "gWn1": self.l1.Wn, "gb1": self.l1.b,
            "gWs2": self.l2.Ws, "gWn2": self.l2.Wn, "gb2": self.l2.b,
        }
        grads = {
            "gWs1": self.l1.dWs, "gWn1": self.l1.dWn, "gb1": self.l1.db,
            "gWs2": self.l2.dWs, "gWn2": self.l2.dWn, "gb2": self.l2.db,
        }
        return params, grads
