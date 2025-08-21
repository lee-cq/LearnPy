#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : c3_root
@Author     : LeeCQ
@Date-Time  : 2020/1/28 14:25

"""
import os, time
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
# from aiohttp.client import ClientSession

from HTTP.common.request_class import HTTPRequests
from HTTP.Download_m3u8.m3u8_4 import M3U8
from sqllib.SQLite import SQLiteAPI
from sqllib.MySQL import TencentMySQL

import logging, sys

# logging 初始化
logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter(
    "[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s"
)
#        格式化：记录时间      进程-线程        -文件名-       函数名                 - 等级 -“message”

# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式

logger.setLevel(logging.DEBUG)  # 设置日志文件等级

DB_NAME = './sup/9c.db'


class AbstractRoot(ABC):
    """抽象类"""

    @abstractmethod
    def get_scr(self):
        pass

    @abstractmethod
    def type_id2name(self, _id: int):
        """给定typeID 返回Type Name"""

    @abstractmethod
    def http_get(self, url, header):
        """HTTP的GET请求接口"""

    @abstractmethod
    def http_post(self, url, header, data):
        """HTTP的POST统一接口，如果有"""


class _Json:
    """从JSon中获取数据  -  txt2sqlite.py"""


class _Root(AbstractRoot):
    """根"""
    HEADER = None

    def __init__(self, chdir: str, http_timeout: int, http_retry: int,
                 header: dict = None):
        self.http_timeout, self.http_retry = http_timeout, http_retry
        if os.path.isdir(chdir):
            self.chdir = os.path.abspath(chdir)
        else:
            raise OSError(f'Unable to Access The Directory: {chdir}, Please Inspect.')
        self.set_header(header)
        # 创建数据库连接
        self.sqlite = SQLiteAPI(DB_NAME)
        self.mysql = TencentMySQL(user='NineC', passwd='NineC123456', db='NineC', warning=False)
        self.mysql.TABLE_PREFIX = 'C3_'

    def set_header(self, header: dict) -> None:
        if header is None: header = dict()
        header.setdefault('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) '
                                        'Chrome/70.0.3538.25 Safari/537.36 Core/1.70.3741.400 QQBrowser/10.5.3863.400')
        self.HEADER = header

    def http_get(self, url, header):
        return HTTPRequests(timeout=self.http_timeout, retry=self.http_retry).get(url, header)[1]

    def http_post(self, url, header, data):
        return HTTPRequests(timeout=self.http_timeout, retry=self.http_retry).post(url, data, header)[1]

    def get_scr(self):
        pass

    def type_id2name(self, _id: int):
        pass

    # http请求相关
    # 数据库相关 - 数据来源
    @abstractmethod
    def run(self):
        """启动接口"""

    @abstractmethod
    def _mysql_create_table(self):
        """创建一个数据表"""


class Text(_Root):
    """获取9CCMS的小说，注意段线程；或者尝试协成

    此版本依旧使用多线程。创建一个统一的网络接口，方便后面切换协程。
    数据结构所有文本数据都放在数据库中，替换 源数据库的
    不拉取封面图片
    """

    def __init__(self, chdir: str = './down', timeout=60, retry=3, threads=1):
        super().__init__(chdir, http_retry=retry, http_timeout=timeout)
        self.chdir = os.path.join(self.chdir, 'text')
        self.text_api = 'HTTP:' + self.sqlite.select(table='api', cols='V', WHERE='K = \"txt\"')[0][0]
        self.threads = threads
        # MySQL
        self.table_name = 'text'
        self._mysql_create_table()  # 创建表
        self.mysql.pooling_sql(max_connections=self.threads)  # 开启多线程

    def _mysql_create_table(self):
        _c = ("id       int(5) unique, "
              "type     int(2), "
              "typeName varchar(5), "
              "name     varchar(110), "
              "pic      varchar(110), "
              "remarks  varchar(200), "
              "time     varchar(30), "
              "story    TEXT"
              )
        return self.mysql.create_table(_c, table_name=self.table_name)

    # 创建表的别名——供外部使用。
    def create_table_text(self):
        return self._mysql_create_table()

    # 生成器查找
    def select_text(self, offset=0, limit=1):
        while True:
            _ = self.sqlite.select(self.table_name, '*', result_type=dict, LIMIT=limit, OFFSET=offset)
            if _:
                yield _[0]
                offset += 1
            else:
                break

    def threads_http(self, text: dict):
        """多线程的http请求包括更新数据库 -- sqlite & MySQL"""
        res = self.http_get(url=f'{self.text_api}{text["id"]}',
                            header=self.HEADER).text
        res = res.replace('document.writeln("', '').rstrip('")')  # 去首尾
        res = res.replace('<br>', '\n').replace('<p>', '').replace('</p>', '\n').replace('&nbsp;', ' ')  # HTML字符
        if len(res) > 10:
            logger.info(f"Downloading {text['name']}")
            text.update({'story': res})
            # print(text.get('story'))
            self.sqlite.update(self.table_name, 'id', text['id'], story=res)
            self.mysql.insert(self.table_name, **text, ignore=True)
            logger.warning('OK')

    def get_text(self):
        contentList = self.select_text()
        # for text in contentList:
        #     self.threads_http(text)
        with ThreadPoolExecutor(self.threads) as pool:
            for text in contentList:
                pool.submit(self.threads_http, text)

    def run(self):
        self.get_text()


class Picture(_Root):
    """获取9CCMS的图片，注意段线程；或者尝试协成"""

    def __init__(self, chdir: str = './down', timeout=60, retry=3):
        super().__init__(chdir, http_retry=retry, http_timeout=timeout)
        self.chdir = os.path.join(self.chdir, 'picture')

    def run(self):
        pass


class Video(_Root):
    """获取9CCMS的视屏，注意段线程；或者尝试协成"""

    def __init__(self, chdir: str = './down', timeout=60, retry=3):
        super().__init__(chdir, http_retry=retry, http_timeout=timeout)
        self.chdir = os.path.join(self.chdir, 'video')

        self.table_name = 'video'

    def _mysql_create_table(self):
        pass

    # 生成器函数
    def select_video(self, where='', offset=0, limit=1):
        while True:
            if not where:
                _ = self.sqlite.select(self.table_name, '*', result_type=dict, LIMIT=limit, OFFSET=offset)
            else:
                _ = self.sqlite.select(self.table_name, '*', result_type=dict, WHERE=where, LIMIT=limit, OFFSET=offset)
            if _:
                yield _[0]
                offset += 1
            else:
                break

    def down_video(self):
        videoList = self.select_video('typeName="JAV高清"')
        for video in videoList:
            # 判断是否已经下载
            logger.info(video['name'])
            M3U8(video['playurl'], save_name=video['name'], local_root='D:/9C/', threads=20,
                 debug_level=2).run()

    def run(self):
        self.down_video()


class NiceCAPI(Text, Picture, Video):
    """9C获取的API数据，总结了他们所有的输入 """


if __name__ == '__main__':
    logger.addHandler(consle_handler)  #
    # 创建日志文件
    file_handler = logging.FileHandler(f"./sup/c3_root-{time.strftime('%Y%m%d%H%M%S')}.log")
    file_handler.setFormatter(formatter)  # 日志文件的格式
    # 终端日志
    logger.addHandler(file_handler)  # 添加处理器

    v = Video()
    v.run()
