# ============================================================================ #
# @Author: Fantasy_Silence                                                     #
# @Time: 2025-12-25                                                            #
# @IDE: Visual Studio Code & PyCharm                                           #
# @Python: 3.9.7                                                               #
# ============================================================================ #
# @Description: This module encapsulates data crawling classes for easy reuse  #
# ============================================================================ #
import os
import time
import random
import requests
from lxml import etree

from src.common.fileTool.filesio import FilesIO


class WebTextCrawler:

    @staticmethod
    def getHTMLtext(
        url: str, city: str = "CD", headers: dict = None, max_retry: int = 0,
        proxies: dict = None
    ) -> None:

        """
        爬取指定URL的网页HTML源代码

        参数
        --------------------------------
        - url: [str], 目标网页URL地址
        - city: [str], 城市简称, 默认为"CD"表示成都
        - headers: [dict], 请求头信息
        - max_retry: [int], 最大重试次数, 默认为0表示一直重试直至获取数据
        - proxies: [dict], 代理ip信息
        return: None
        """
        
        ## ------ 检查输入 ------ ##
        if not isinstance(url, str):
            print("[Error] URL地址必须为字符串类型!")
            return
        
        ## ------ 设置最大重试次数 ------ ##
        max_retry_num = 0       # 总请求次数用于计数，并进行是否达到最大重试次数的判断
        if max_retry == 0:
            # 表示一直重试直至获取数据
            flag = "True"
        else:
            flag = "max_retry <= %d" % max_retry

        ## ------ 创建存放HTML源代码文件的文件夹 ------ ##
        folder_name = "%s_HTMLs" % city
        data_folder = os.path.join(FilesIO.getHTMLtext(), folder_name)
        if not os.path.exists(data_folder):
            os.mkdir(data_folder)
        else:
            pass

        ## ------ 获取并保存HTML源代码文件 ------ ##
        delay = random.randint(10, 20)
        # 因为URL结构的不同，先单独爬取第一页
        while eval(flag):
            max_retry_num += 1

            # ------ 设置一个随机延迟,避免被反爬 ------ #
            for i in range(delay):
                print(f"{delay}s后开始爬取...,{delay - i:2}s", end="\r")
                time.sleep(1)
            print(f"开始爬取第1页...            ", end="\r")

            # ------ 发送请求并设置编码 ------ #
            response = requests.get(url=url, headers=headers, proxies=proxies)
            response.encoding = "utf-8"

            # ------ 获取html文件并储存 ------ #
            tree = etree.HTML(response.text)
            if len(tree.xpath('//div[@class="property"]')) != 0:
                file_name = "%s_page_%d.html" % (city, 1)
                path = FilesIO.getHTMLtext("%s/%s" % (folder_name, file_name))
                with open(path, "w", encoding="utf-8") as f:
                    f.write(response.text)
                print("Get data from page_%d successfully!" % 1)
                # 数据请求成功，循环即将退出(break)，将该数字重置为0，以便下次继续使用
                max_retry_num = 0
                break
            else:
                print("ERROR: Failed to get data from page_1. Retry...")
        
        else:
            # 请求失败，循环正常退出，没走break
            # 说明达到最大重试次数，退出循环时将该数字重置为0，以便下次继续使用
            max_retry_num = 0
            print("ERROR: When getting data from page_1, max retry exceeded....")
            

        # 爬取剩余页面数据，还剩大概50页
        for i in range(2, 51):
            while eval(flag):
                max_retry_num += 1

                # ------ 设置一个随机延迟,避免被反爬 ------ #
                for j in range(delay):
                    print(f"{delay}s后开始爬取第{i}页...,{delay - j:2}s", end="\r")
                    time.sleep(1)
                print(f"开始爬取第{i}页...            ", end="\r")

                # ------ 发送请求并设置编码 ------ #
                response = requests.get(url=url + "p%d/" % i, headers=headers, proxies=proxies)
                response.encoding = "utf-8"

                # ------ 获取html文件并储存 ------ #
                tree = etree.HTML(response.text)
                if len(tree.xpath('//div[@class="property"]')) != 0:
                    file_name = "%s_page_%d.html" % (city, i)
                    path = FilesIO.getHTMLtext("%s/%s" % (folder_name, file_name))
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(response.text)
                    print("Get data from page_%d successfully!" % i)
                    # 数据请求成功，循环即将退出(break)，将该数字重置为0，以便下次继续使用
                    max_retry_num = 0
                    break
                else:
                    print("ERROR: Failed to get data from page_%d. Retry..." % i)
            
            else:
                # 请求失败，循环正常退出，没走break
                # 说明达到最大重试次数，退出循环时将该数字重置为0，以便下次继续使用
                max_retry_num = 0
                print("ERROR: When getting data from page_%d, max retry exceeded...." % i)
