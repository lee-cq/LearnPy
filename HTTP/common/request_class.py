#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : request_class.py
@Author     : LeeCQ
@Date-Time  : 2019/12/16 18:23

"""
import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
# logger.addHandler(consle_handler)  # 添加控制台

import requests, time, urllib3
from bs4 import BeautifulSoup


def header_2_dict(header: str) -> dict:
    """把header字符串转化为dict"""
    headers, split_char = dict(), ': '
    for line in header.split('\n'):
        header = line.split(split_char)
        header_name = header.pop(0).strip()
        header_value = split_char.join(header).strip()
        if header_name and header_value:
            headers.setdefault(header_name, header_value)
    return headers


def cookie_2_dict(cookies: str) -> dict:
    """把一个Headers中的cookie转化为Requests可以接受的dict"""
    # return {k: v for cookie in cookies.split('; ') for k, v in cookie.split('=')}
    _d = dict()
    cookies = cookies.strip('\n').strip('\t').strip()
    for cookie in cookies.split('; '):
        # print(cookie, cookie.split('='))
        k, v = cookie.split('=', maxsplit=2)
        _d[k] = v
    return _d


class RequestsSession:
    """创建一个包含Session的Requests请求。"""

    def __init__(self, timeout, retry):
        """

        :param timeout: 请求的超时时间
        :param retry: 返回错误时的重试次数
        """
        self.retry, self.timeout = retry, timeout
        self.httpClient = requests.Session()
        self.httpClient.verify = False
        urllib3.disable_warnings()
        self.httpClient.headers.update(
            {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
                           'Chrome/78.0.3904.108 Safari/537.36',
             }
        )

    def __request(self, url, header: dict = None, data: str = None, **kwargs):
        """GET & POST统一接口"""
        n, status_code, e = self.retry, -1, ''
        if header is None: header = dict()
        if isinstance(header, str): header = header_2_dict(header)
        if isinstance(data, str): data = data.encode('utf8', 'ignore')

        while n:
            n -= 1
            try:
                if data is not None:
                    header.setdefault('Content-Length', str(len(data)))
                    _res = self.httpClient.post(url, data=data, headers=header, timeout=self.timeout, verify=False,
                                                **kwargs)
                else:
                    _res = self.httpClient.get(url, headers=header, timeout=self.timeout, verify=False, **kwargs)
                status_code = _res.status_code
                if _res.status_code == 200:
                    return _res
                else:
                    pass  # waring
            except Exception as _e:
                e = _e
                logger.debug(f'HTTPError: {e}')
            time.sleep(2)
        # ========== waring ================
        return str(status_code) + ': ' + str(e)

    def set_cookies(self, cookies: dict):
        """向Session中更新Cookies. """
        self.httpClient.cookies.update(cookies)

    def set_headers(self, headers: (str, dict)):
        """向Session中更新Headers. """
        if isinstance(headers, str): headers = header_2_dict(headers)
        self.httpClient.headers.update(headers)

    def request_get(self, url, header: dict or str = None, **kwargs) -> requests.Response:
        """创建并返回一个GET请求

        :param url:
        :param header:
        :param kwargs:
        :return:
        """
        return self.__request(url, header, **kwargs)

    def request_post(self, url, data: str or bytes = '', header: dict or str = None, **kwargs) -> requests.Response:
        """创建并返回一个POST请求。

        :param url:
        :param data:
        :param header:
        :param kwargs:
        :return:
        """
        return self.__request(url, data=data, header=header, **kwargs)

    @staticmethod
    def __bs4(_res):
        """BeautifulSoup的接口，

        尝试返回一个BeautifulSoup对象，否则原样返回。
        这是由于，_res可能时错误字符串。
        """
        try:
            return BeautifulSoup(_res.text, 'lxml')
        except:
            return _res

    def bs4_get(self, url, header: dict = None) -> BeautifulSoup and str:
        """创建一个GET请求，正常返回一个BeautifulSoup对象。"""
        _ = self.request_get(url, header=header)
        return self.__bs4(_)

    def bs4_post(self, url, data: str = '', header: dict = None) -> BeautifulSoup and str:
        """创建一个POST请求，正常返回一个BeautifulSoup对象。"""
        _ = self.request_post(url, header=header, data=data)
        return self.__bs4(_)


class HTTPRequests:
    """普通的HTTPRequests的封装。"""
    HEADER = {}

    def __init__(self, debug=False, html_encode='utf8', timeout=3, retry=3, verify=False):
        self.debug = debug
        self.encode = html_encode
        self.timeout = timeout
        self.retry = retry
        self.verify = verify

    def __requests_get(self, _url: str, header: dict, data=None):
        """取得requests.get和所用的时间；
        ！！ 此函数仅限 - __requests_200()调用 ！！

        :return: response 对象, 运行时间
        """
        if header is None:
            header = {}
        start: float = time.time()
        header.setdefault('User-Agent',
                          'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.102 Safari/537.36 Edge/18.18362')

        urllib3.disable_warnings()
        try:
            if data is None:
                _res = requests.get(_url, headers=header, verify=self.verify, timeout=self.timeout)
            else:
                _res = requests.post(_url, data=data, headers=header, verify=self.verify, timeout=self.timeout)
            return _res.status_code, _res, time.time() - start
        except:
            return -1, '超时', 0  # 占位， 否则会出现错误

    def __requests_200(self, _url, header, data=None):
        """判断页面返回码；返回结果"""
        n = self.retry
        while n:
            n -= 1
            status_code, __page, _runtime = self.__requests_get(_url, header, data=data)
            if status_code == 200:
                __page.encoding = self.encode
                return _runtime, __page  # 校验，内容
            time.sleep(1)
        print(f"重试次数用尽:{_url}")
        return -1, _url  # 错误，——url

    def get(self, _url, header=None):
        """Requests get() -

        :return: runtime, Response对象
        """
        return self.__requests_200(_url, header)

    def post(self, _url, _data, header=None):
        """Requests post() -

        :return: runtime, Response对象
        """
        return self.__requests_200(_url, header, data=_data)


__all__ = ['RequestsSession', 'HTTPRequests', 'header_2_dict']

if __name__ == '__main__':
    # HTTPRequests().get('http://baidu.com')
    c = cookie_2_dict(
        'SERVERID=1ebdc1cc2a3d66d97da2b6d9c90558b4|1582813778|1582813669; b9bfb73afe1cd39b_gr_cs1=222149547; b9bfb73afe1cd39b_gr_last_sent_cs1=222149547; gr_user_id=17aa4a84-17b1-4f07-8140-750978b4139f; grwng_uid=d152b857-d5a6-4542-a9e3-38d9358a3648; UM_distinctid=16f50e4b0e81e2-0c956a80205ff4-7f7d5d36-2c600-16f50e4b0e92b4')
    print(c)
