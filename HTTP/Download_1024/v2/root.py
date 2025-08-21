#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : FD_v1.py
@Author     : LeeCQ
@Date-Time  : 2020/1/29 14:06

包含种子， 图片，小说，在线视频


在线视频：
    1. 抓内嵌框架的地址 --  id
        <iframe src="https://baiduyunbo.com/?id=W6pRgcUw"
                width="680"
                height="520"
                scrolling="no"
                frameborder="0">
        </iframe>
    2. 抓JavaScript - 变量m3u8url
        var m3u8url = 'https://m3u8.cdnpan.com/'+getQueryString('id')+'.m3u8'
    3. 拼装m3u8URL
"""
from requests import (get as _get,
                      post as _post
                      )
from os import path as _path, makedirs
from abc import abstractmethod, abstractproperty
from bs4 import BeautifulSoup

DB_NAME = 'v2_9c.db'


class Bt1024Error(Exception): pass


class HTTPError(Bt1024Error): pass


class Root:
    """包含基础的函数方法：

    预期包含的方法：
        1. HTTP的请求入口，封装请求头。
        2. 解析所有目录页的解析规则。
            2.1. 主页请求   <- http://q1.kcl20190711.xyz/pw/
            2.2. 目录页请求 <- http://q1.kcl20190711.xyz/pw/thread.php?fid=112
        3. 数据库的链接 --
        4. MySQL数据库的链接
    """
    HEADER = {'User-Agent': 'Mozilla/5.0 (Windows; U; Windows NT 6.1; en-US; rv:1.9.1.6) Gecko/20091201 Firefox/3.5.6',
              }

    def __init__(self, domain, root_dir: str = './down',
                 retry: int = 5, timeout: int = 30, encoding='utf8',
                 ):
        from sqllib import SQLiteAPI, TencentMySQL  # 导入SQLite

        self.DOMAIN,self.encoding = domain, encoding
        self.retry, self.timeout = retry, timeout
        self.DIR = _path.abspath(root_dir)

        makedirs(self.DIR, exist_ok=True)
        #
        self.sqlite = SQLiteAPI(_path.join(self.DIR, DB_NAME))  # 创建SQLite数据库
        # 创建MySQL - 链接到TencentMySQL - NiceC 数据库  -  使用前缀 'bt1024_'
        self.mysql = TencentMySQL(user='NineC', passwd='NineC123456', db='NineC')
        self.mysql.set_prefix('bt1024_')  # 设置前缀 "bt1024_"
        self.mysql.pooling_sql()  # 默认开10个线程

    def __requests(self, url: str, data=None, header: dict = None):
        """HTTP_GET请求的统一接口，重试三次"""
        n, __, header = self.retry, -1, header or self.HEADER
        while n:
            try:
                if not data:
                    __ = _get(url, headers=header)
                else:
                    __ = _post(url, data=data, headers=header)
                if __.status_code == 200:
                    __.encoding = self.encoding
                    return __
                else:
                    n -= 1

            except Exception:
                n -= 1
        return __.status_code

    def http_get(self, url, header: dict = None):
        return self.__requests(url, header)

    def http_post(self, url, data: str, header: dict = None):
        return self.__requests(url, data=data, header=header)

    def parse_domain(self):
        """解析主页"""
        page = self.http_get(self.DOMAIN, )
        if isinstance(page, int):
            raise HTTPError(f'HTTP请求失败：{page}')
        page = BeautifulSoup(page.text, 'lxml')
        print(page)
        # 解析详情

    def parse_catalogue(self, url, header: dict = None):
        """解析目录页"""
        page = self.http_get(url, header)
        if isinstance(page, int):
            pass
        # 解析详情


class Photo(Root):
    """包含了图片相关的所有方法

    预期方法：
        1. 解析一个相册的图片URL
        2. 把图片列表放在一个列表中转字符串后添加到数据库。
        2. 下载每一张图片
    """


class Text(Root):
    """包含了小说相关的所有方法：

    预期的方法：
        1. 解析小说的内容
        2. 处理HTML标签
        3. 把小说内容添加到数据库； -- Bt1024.db {name, tag, story, date}
        4. 从数据库中合并为txt文件到指定位置。
    """


class VideoTorrent(Root):
    """包含了视频种子的所有方法：

    预期的方法：
        1. 解析一个内容网址的所有种子下载页 <- http://q1.kcl20190711.xyz/pw/html_data/5/2001/4578938.html
                    -> http://www1.downsx.net/torrent/AA8C1E55F1BCE3CFF914DDD97AA8A41B58618BCD
        2. 【思考】：缩略图怎么办？
        3. 从种子下载页解析一个磁力链接地址 -> magnet:?xt=urn:btih:AA8C1E55F1BCE3CFF914DDD97AA8A41B58618BCD&dn=6268.VIP@tokyo_hot-n0907&tr=http://ya.97ro.org/
        4. 将磁力链接储存到数据库中。
        5. 【？？】：使用磁力链接调用下载软件或者写的脚本下载文件
    """


class VideoM3U8(Root):
    """包含了在线视频的所有方法：

    预期的方法：
        1. 解析m3u8地址

    """


if __name__ == '__main__':
    Root('http://q1.kcl20190711.xyz/pw/').parse_domain()
