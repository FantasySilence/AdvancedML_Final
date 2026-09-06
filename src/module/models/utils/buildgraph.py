# =================================== #
# @Author: Fantasy_Silence            #
# @Time: 2026-01-17                   #
# @IDE: Visual Studio Code & PyCharm  #
# @Python: 3.9.7                      #
# =================================== #
# @Description:  GNN graph builder    #
# =================================== #
import numpy as np
from sklearn.neighbors import NearestNeighbors


def build_knn_graph_lonlat(lon, lat, k=15, alpha_self=0.5, eps=1e-6):

    lon = np.asarray(lon, dtype=np.float64)
    lat = np.asarray(lat, dtype=np.float64)
    N = lon.shape[0]

    lat0 = float(np.mean(lat))
    lon0 = float(np.mean(lon))
    m_per_deg_lat = 111132.0
    m_per_deg_lon = 111320.0 * np.cos(np.deg2rad(lat0))

    x = (lon - lon0) * m_per_deg_lon
    y = (lat - lat0) * m_per_deg_lat
    coords = np.stack([x, y], axis=1)

    nbrs = NearestNeighbors(n_neighbors=k + 1).fit(coords)
    dist, idx = nbrs.kneighbors(coords)

    dist_n = dist[:, 1:]
    idx_n = idx[:, 1:].astype(np.int64)

    w = 1.0 / (dist_n + eps)
    w = w / (np.sum(w, axis=1, keepdims=True) + eps)

    neighbors = np.concatenate([np.arange(N)[:, None], idx_n], axis=1)  # (N,k+1)
    weights = np.concatenate(
        [np.full((N, 1), alpha_self, dtype=np.float32),
         ((1.0 - alpha_self) * w).astype(np.float32)],
        axis=1
    )
    return neighbors, weights
