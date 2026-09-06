# ======================================================= #
# @Author: Fantasy_Silence                                #
# @Time: 2025-12-11                                       #
# @IDE: Visual Studio Code & PyCharm                      #
# @Python: 3.9.7                                          #
# ======================================================= #
# @Description:                                           #
# This module stores some commonly used constants         #
# ======================================================= #
# 这里的ak密钥只是一个示例，请自行替换...
# AK_KEY = "qlUS3FHc9TA3KlnevxYDOrC2gzxjttEJ"
AK_KEY = "Z5CdwnD18hEKQcHgEgBiGvFYlnrOqGWC"

# ------ 常量表 ------ #
CONST_TABLE = {

    # ------ URL地址,用于获取二手房数据 ------ #
    "URL": {
        "CD": "https://cd.58.com/ershoufang/",
        "BJ": "https://bj.58.com/ershoufang/"
    },

    # ------ 解析数据的xpath表达式 ------ #
    "XPATH": {
         # 信息存储位置的根路径
        "ROOT_PATH": "//div[@class='property']",

        # 用于解析房价的xpath表达式
        "HOUSE_PRICE": "//div[@class='property']//div[2]/div[2]//span[@class='property-price-total-num']/text()",

        # 用于解析住房地址的xpath表达式
        "HOUSE_LOCATION": "//div[@class='property']//div[2]/div[1]//section/div[2]/p[2]//text()",

        # 用于解析住房小区地址的xpath表达式
        "COMMUNITY_LOCATION": "//div[@class='property']//div[2]/div[1]//section/div[2]/p[1]//text()",

        # 用于解析房屋面积的xpath表达式
        "HOUSE_AREA": "//div[@class='property']//div[2]/div[1]//section//p[2]/text()",

        # 用于解析每平方米价格的xpath表达式
        "UNIT_PRICE": "//div[@class='property']//div[2]/div[2]/p[2]/text()",

        # 用于解析卫生间数量(卫)的xpath表达式
        "HOUSE_BATHROOM_NUM": "//div[@class='property']//div[2]//section//p[1]/span[5]/text()",

        # 用于解析客厅数量(厅)的xpath表达式
        "HOUSE_LIVINGROOM_NUM": "//div[@class='property']//div[2]//section//p[1]/span[3]/text()",

        # 用于解析卧室数量(室)的xpath表达式
        "HOUSE_BEDROOM_NUM": "//div[@class='property']//div[2]//section//p[1]/span[1]/text()",

        # 用于解析朝向的xpath表达式
        "HOUSE_FACING": "//div[@class='property']//div[2]//section//p[3]/text()",

        # 用于解析房龄的xpath表达式
        "HOUSE_AGE": "//div[@class='property']//div[2]//section//p[last()]/text()",

        # 用于解析房屋楼层信息的xpath表达式
        "HOUSE_FLOOR": ".//div[2]//section/div[1]/p[position()>=2]/text()",

        # 用于解析房屋交易信息的tag
        "HOUSE_TAG": ".//div[2]//section/div[3]/span/text()",
    },
    "CITY_CENTER": {
        "CD": {"LNG": 104.06332036184781, "LAT": 30.659820156060174},
        "BJ": {"LNG": 116.40739581205716, "LAT": 39.90421123182221}
    },

    # ------ 城市名称 ------ #
    "CITY": {
        "BJ": "北京市", "CD": "成都市"
    }
}
