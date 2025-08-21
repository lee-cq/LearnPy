#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : down_QYN.py
@Author     : LeeCQ
@Date-Time  : 2019/12/30 21:52

下载 - 庆余年
"""
import sys, logging

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(threadName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
# logger.addHandler(consle_handler)  #

from HTTP.Download_m3u8.m3u8_2 import M3U8
from FTP.FTP_client import UFile
import re, time, requests, urllib3


class QinYuNian:
    """下载 - 庆余年：

    """
    HEADER = dict()

    def __init__(self, url: str, retry=5, timeout=10, local_path='./'):
        self.url = url
        self.retry = retry
        self.timeout = timeout

        self.local_path = local_path if local_path.endswith('/') else local_path + '/'

    def __request_200(self, url, header):
        """REQUESTS 方法接口

        :return class response (http响应), int(花费时间)
        """
        urllib3.disable_warnings()
        n = self.retry
        _start = time.time()
        while n:
            n -= 1
            try:
                __res = requests.get(url, headers=header, verify=False)
                if __res.status_code == 200:
                    return __res, time.time() - _start
            except:
                logger.warning(f'HTTP请求错误：{url}')
                raise
        logger.error(f"重试用尽：{url}")
        return 'Error', -1

    @staticmethod
    def re_videoList(text):
        """ ->>> 可重写模块 <> 解析视频列表 <<<-

        :return [(name, url), ...]

        """
        a = re.findall(r"<li><a .*?title='(.*?)'.*?href='(.*?)'.*?>.*?</a></li>", text)
        return a

    @staticmethod
    def re_m3u8URL(text):
        """ ->>> 可重写模块 <> 解析m3u8文件地址 <<<-

        :return URL:str
        """
        a = \
        re.findall(r'<mip-iframe layout="responsive" src="/play\.php\?url=(.*?)" .*?></mip-iframe>', text)[0]
        return a

    def parse_m3u8_list(self):
        """ 下载并解析视频列表 -> list

        :return [(name, url), ...]
        """
        page, _ = self.__request_200(self.url, self.HEADER)
        if _ < 0:
            return -1, "视频列表下载失败"
        # print(page.text)
        videos = self.re_videoList(page.text)
        return 0, videos

    def run(self):
        host = self.url[:self.url.index('/', 8)]

        _, videos = self.parse_m3u8_list()
        if _ < 0:
            logger.error(videos)
            return -1, "Error"
        logger.info(f"解析到{len(videos)}个视频播放地址 ...")

        for n, v in videos:
            m3u8, _ = self.__request_200(host+v, self.HEADER)
            if _ >= 0:
                print(m3u8.text)
                m3u8 = self.re_m3u8URL(m3u8.text)
                M3U8(url_m3u8=m3u8, local_path=self.local_path + n).run()
            else:
                logger.error(f"视频：{n}({v}) m3u8地址解析失败")
            with UFile() as ftp:
                ftp.upload_dir(f'/videos/m3u8/庆余年/{n}', self.local_path+n)


if __name__ == '__main__':
    QinYuNian('https://www.mahuaba.com/p/58661-0-0.html').run()
