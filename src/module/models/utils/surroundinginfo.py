# ============================================================================= #
# @Author: Fantasy_Silence                                                      #
# @Time: 2026-01-15                                                             #
# @IDE: Visual Studio Code & PyCharm                                            #
# @Python: 3.9.7                                                                #
# ============================================================================= #
# @Description: Convert the surrounding supporting information of the house     #
# into an intensity map                                                         #
# ============================================================================= #
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class SurroundingInfoEncoder(BaseEstimator, TransformerMixin):

    def __init__(self):
        super().__init__()

    
    def fit(self, X, y=None):
        return self
    
    def transform(self, X: pd.DataFrame) -> np.ndarray:

        """
        将房屋周边支持信息转换为强度图

        参数
        ------------------
        - X: [pd.DataFrame], 房屋周边信息
        - return: [np.ndarray], 编码后的强度图数组，形状为 (N, C, H, W)
        """

        # ------ 第一步，获取数据中包含的房屋周边信息 ------ #
        data = X.copy()
        features = ["busAround", "schoolAround", "parkAround", "shopping_mallAround", "subwayAround"]
        F = data[features].to_numpy(dtype=np.float32)  # (N, 5)

        # ------ 第二步，建立网格 ------ #
        lon = data["longitude"].to_numpy()
        lat = data["latitude"].to_numpy()

        # ------ 小范围内近似将“纬度差/经度差”转为米制坐标 ------ #
        lat0 = float(np.mean(lat))
        lon0 = float(np.mean(lon))
        m_per_deg_lat = 111132.0
        m_per_deg_lon = 111320.0 * np.cos(np.deg2rad(lat0))

        x = (lon - lon0) * m_per_deg_lon
        y = (lat - lat0) * m_per_deg_lat

        cell = 200.0   # 网格大小
        xmin, xmax = x.min(), x.max()
        ymin, ymax = y.min(), y.max()

        nx = int(np.floor((xmax - xmin) / cell)) + 1
        ny = int(np.floor((ymax - ymin) / cell)) + 1

        ix = ((x - xmin) / cell).astype(int)
        iy = ((y - ymin) / cell).astype(int)

        # ------ 第三步，构建强度图 ------ #
        C = F.shape[1]
        grid_sum = np.zeros((C, ny, nx), dtype=np.float32)
        grid_cnt = np.zeros((ny, nx), dtype=np.float32)

        for i in range(len(data)):
            grid_sum[:, iy[i], ix[i]] += F[i]
            grid_cnt[iy[i], ix[i]] += 1.0
        grid_mean = grid_sum / np.maximum(grid_cnt[None, :, :], 1.0)  # (5, ny, nx)
        g_min = grid_mean.reshape(C, -1).min(axis=1)[:, None, None]
        g_max = grid_mean.reshape(C, -1).max(axis=1)[:, None, None]
        grid_norm = (grid_mean - g_min) / np.maximum(g_max - g_min, 1e-6)

        k = 21
        r = k // 2

        # padding
        pad = ((0,0), (r,r), (r,r))
        G = np.pad(grid_norm, pad_width=pad, mode="constant", constant_values=0.0)  # (5, ny+2r, nx+2r)
        # 构造最终输出的张量
        output = np.zeros((len(data), C, k, k), dtype=np.float32)
        for i in range(len(data)):
            cy = iy[i] + r
            cx = ix[i] + r
            output[i] = G[:, cy-r:cy+r+1, cx-r:cx+r+1]
        
        return output
