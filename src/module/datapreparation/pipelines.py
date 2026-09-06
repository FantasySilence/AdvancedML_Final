# ================================================================== #
# @Author: Fantasy_Silence                                           #
# @Time: 2026-01-15                                                  #
# @IDE: Visual Studio Code & PyCharm                                 #
# @Python: 3.9.7                                                     #
# ================================================================== #
# @Description: pipelines for preprocessing housing data crawled     #
# ================================================================== #
import os
import numpy as np
import pandas as pd
from geopy.distance import geodesic
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OrdinalEncoder
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import FunctionTransformer
from sklearn.base import BaseEstimator, TransformerMixin

from src.common.fileTool.filesio import FilesIO
from src.common.infoTool.const import CONST_TABLE


class PipeLineForHousingData(BaseEstimator, TransformerMixin):

    """
    数据预处理
    """

    def __init__(self, city_name: str=None, is_save: bool=False) -> None:
        
        self.is_save = is_save
        if city_name is not None:
            self.city_name = city_name
        else:
            print("ERROR: City name required...")
            exit(1)
    

    def fit(self, X, y=None):
        return self


    def transform(self, X: pd.DataFrame) -> pd.DataFrame:

        # ------ 第〇步，分离各个类别 ------ #
        dummy_attribs = [
            "houseOrientation", "houseHousingPeriod", "houseFloorType"
        ]
        num_attribs = [
            "longitude", "latitude", "houseArea", "houseAge", 
            "houseFloorSum", "distance"
        ]
        cat_attribs = [
            "houseBedroom", "houseBathroom", "houseLivingRoom"
        ]
        log_attribs = ["unitPrice"]

        # ------ 第一步，数据清洗与特征工程 ------ #
        pipeline_step_1 = Pipeline([
            # 计算并添加距离市中心的距离
            ("distance_to_city_center", DistanceToCityCenter(self.city_name)),
            # 某些NA值并非缺失值，这部分替换为None
            ("replace_na", ReplaceNAtoNone()),
            # 去掉ID和houseLoc列
            ("drop_columns", DropColumns()),
        ])
        X = pipeline_step_1.fit_transform(X)

        # ------ 第二步，数据预处理 ------ #
        num_pipeline = Pipeline([
            # 填充缺失值，填充策略为以均值填充
            ("imputer", SimpleImputer(strategy="mean")),
            # 标准化
            ("std_scaler", StandardScaler()),
        ])      # 连续变量处理
        
        cat_pipeline = Pipeline([
            # 填充缺失值，填充策略为以出现次数最多的类别填充
            ("imputer", SimpleImputer(strategy="most_frequent")),
            # 对部分分类变量编码
            ("ordinal_encoder", OrdinalEncoder()),
        ])      # 分类变量处理

        # ------ 第三步，整合为一个管道 ------ #
        pipeline_step_2 = ColumnTransformer([
            ("num", num_pipeline, num_attribs),
            ("cat", cat_pipeline, cat_attribs),
            ("dummy", "passthrough", dummy_attribs),
            # 对房价和单位房价取对数
            ("target", FunctionTransformer(np.log), log_attribs),
        ]) 
        X = pipeline_step_2.fit_transform(X)

        # ------ 第四步，以DataFrame的形式输出，并对剩余分类变量编码 ------ #
        X_df = pd.DataFrame(
            X, columns=num_attribs + cat_attribs + dummy_attribs + log_attribs
        )
        X_df_dummy = pd.get_dummies(X_df[dummy_attribs], drop_first=True)
        target = X_df["unitPrice"]
        X_df.drop(
            dummy_attribs + [
                "unitPrice", "longitude", "latitude"
            ], 
            axis=1, inplace=True
        )
        X_df = pd.concat([X_df, X_df_dummy], axis=1)
        X_df["unitPrice"] = target

        # ------ 第五步，持久化存储 ------ #
        if self.is_save:
            # 创建存放数据的文件夹
            folder_name = "processed_data"
            data_folder = os.path.join(FilesIO.getDataset(), folder_name)
            if not os.path.exists(data_folder):
                os.mkdir(data_folder)
            else:
                pass

            # 以csv形式存储
            X_df.to_csv(
                FilesIO.getDataset(
                    "%s/%s_housing_data_processed.csv" % 
                    (folder_name, self.city_name)
                ), index=False, encoding="utf-8-sig"
            )
        return X_df

class TargetVaribleSplit(BaseEstimator, TransformerMixin):

    """
    用于分离自变量与目标值
    """

    def __init__(self, target: str="unitPrice") -> None:
        
        self.target_variable = target

    def fit(self, X, y=None):
        return self
    
    def transform(self, X: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:

        y = X[self.target_variable].copy()
        X = X.drop(self.target_variable, axis=1)
        return X, y


class DistanceToCityCenter(BaseEstimator, TransformerMixin):

    """
    数据处理模块——计算到市中心的距离
    """

    def __init__(self, city_name: str=None) -> None:

        self.city_name = city_name


    def fit(self, X, y=None):
        return self
    

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:

        """
        计算到市中心的距离
        """

        city_center_location = (
            CONST_TABLE["CITY_CENTER"][self.city_name]["LAT"],
            CONST_TABLE["CITY_CENTER"][self.city_name]["LNG"]
        )
        X.dropna(subset=["latitude", "longitude"], inplace=True)
        X.reset_index(drop=True, inplace=True)
        for i in range(len(X)):
            loc = (X.loc[i, "latitude"], X.loc[i, "longitude"])
            distance = geodesic(loc, city_center_location).kilometers
            X.loc[i, "distance"] = distance
        return X


class DropColumns(BaseEstimator, TransformerMixin):

    def fit(self, X, y=None):
        return self


    def transform(self, X:pd.DataFrame) -> pd.DataFrame:

        cols_to_drop = ["ID", "houseLoc", "housePrice"]
        X = X.drop(columns=cols_to_drop)
        return X


class ReplaceNAtoNone(BaseEstimator, TransformerMixin):

    """
    数据处理模块——NA值处理
    """

    def fit(self, X, y=None):
        return self


    def transform(self, X:pd.DataFrame) -> pd.DataFrame:

        """
        某些列中NA并不代表缺失值，替换为None
        """

        X["houseHousingPeriod"].fillna("None", inplace=True)
        return X

