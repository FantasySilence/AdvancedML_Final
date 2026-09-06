# =============================================================== #
# @Author: Fantasy_Silence                                        #
# @Time: 2026-01-16                                               #
# @IDE: Visual Studio Code & PyCharm                              #
# @Python: 3.9.7                                                  #
# =============================================================== #
# @Description:  im2col and col2im functions for CNN operations   #
# =============================================================== #
import numpy as np

def im2col(
        input_data: np.ndarray, filter_h: int, filter_w: int, stride=1, pad=0
) -> np.ndarray:

    """
    将输入数据转换为二维数组，以便执行卷积操作。

    参数：
    ----------
    - input_data : 4维数组，形状为 (数据量, 通道, 高, 长)表示输入数据（如图像数据）。
    - filter_h : [int]，滤波器的高度。
    - filter_w : [int]，滤波器的宽度。
    - stride : [int]，步幅，默认值为 1。
    - pad : [int]，填充大小，默认值为 0。

    returns：col : 2维数组, 转换后的二维数组，形状为 (输出元素总数, 每个元素展开的维度)。
    """
    
    N, C, H, W = input_data.shape
    # 计算输出特征图的高度和宽度
    out_h = (H + 2 * pad - filter_h) // stride + 1
    out_w = (W + 2 * pad - filter_w) // stride + 1

    # 对输入数据进行填充
    img = np.pad(input_data, [(0, 0), (0, 0), (pad, pad), (pad, pad)], 'constant')
    col = np.zeros((N, C, filter_h, filter_w, out_h, out_w))

    # 遍历滤波器的每个位置，将其值从输入数据中提取出来
    for y in range(filter_h):
        y_max = y + stride * out_h
        for x in range(filter_w):
            x_max = x + stride * out_w
            col[:, :, y, x, :, :] = img[:, :, y:y_max:stride, x:x_max:stride]

    # 转置并转换为二维数组
    col = col.transpose(0, 4, 5, 1, 2, 3).reshape(N * out_h * out_w, -1)
    return col


def col2im(
        col, input_shape: tuple[int], filter_h: int, filter_w: int, stride=1, pad=0
) -> np.ndarray:
    
    """
    将二维数组还原为与输入形状相同的高维数据。

    参数：
    ----------
    - col : 2维数组,展开的输入数据，形状为 (输出元素总数, 每个元素展开的维度)。
    - input_shape : [tuple]，输入数据的形状，例如 (10, 1, 28, 28)。
    - filter_h : [int]，滤波器的高度。
    - filter_w : [int]，滤波器的宽度。
    - stride : [int]，步幅，默认值为 1。
    - pad : [int]，填充大小，默认值为 0。

    returns：img: 4维数组,还原后的数据，形状为 input_shape。
    """

    N, C, H, W = input_shape
    # 计算输出特征图的高度和宽度
    out_h = (H + 2 * pad - filter_h) // stride + 1
    out_w = (W + 2 * pad - filter_w) // stride + 1

    # 将二维数组还原为适当的形状
    col = col.reshape(N, out_h, out_w, C, filter_h, filter_w).transpose(0, 3, 4, 5, 1, 2)

    # 初始化填充后的图像矩阵
    img = np.zeros((N, C, H + 2 * pad + stride - 1, W + 2 * pad + stride - 1))

    # 遍历滤波器的每个位置，将展开的值还原到正确的位置
    for y in range(filter_h):
        y_max = y + stride * out_h
        for x in range(filter_w):
            x_max = x + stride * out_w
            img[:, :, y:y_max:stride, x:x_max:stride] += col[:, :, y, x, :, :]

    # 移除填充部分并返回图像
    return img[:, :, pad:H + pad, pad:W + pad]
