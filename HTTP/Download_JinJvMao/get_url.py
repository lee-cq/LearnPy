#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : get_url.py
@Author     : LeeCQ
@Date-Time  : 2020/7/31 17:05
"""

from HTTP.common.request_class import RequestsSession
from selenium.webdriver import Chrome
from time import sleep
from pathlib import Path
from m3u8down import M3U8
import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)  # 日志文件的格式


class GetURL(RequestsSession):
    """获取文件的URL"""

    def __init__(self, timeout=60, retry=3):
        super().__init__(timeout, retry)
        self.b = Chrome()

    @staticmethod
    def create_urls():
        """构建URL"""
        return [f'https://www.cmdy5.com/play/59507.html?59507-1-{i}' for i in range(15, 27)]

    def get_m3u8(self, _url):
        """GET"""
        self.b.get(_url)
        self.b.implicitly_wait(10)
        return self.b.find_element_by_xpath('//*[@id="playleft"]/iframe[2]').get_attribute('src')

    def m3u8_index(self):
        """G"""
        for url in self.create_urls():
            sleep(1)
            print(url.split('-')[-1], self.get_m3u8(url))


class Down:
    """下载"""

    def __init__(self, file):
        self.file = file

    def parse(self):
        """解析"""
        return [(m.split(' ')[0], m.split(' ')[-1].split('url=')[-1])
                for m in Path(self.file).read_text().split('\n')
                ]

    def down(self):
        """down"""
        for i, u in self.parse():
            print(i, u)
            M3U8(u,
                 local_root=r'E:\京剧猫',
                 save_name=str(i)
                 ).run()


if __name__ == '__main__':
    logger.setLevel(logging.DEBUG)  # 设置日志文件等级
    logger.addHandler(console_handler)
    Down('./data.txt').down()
