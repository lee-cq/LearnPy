#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : CaiYun_v1
@Author     : LeeCQ
@Date-Time  : 2020/2/27 11:55

"""
import json
import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

import time

try:
    from HTTP.common import RequestsSession as _Requests, Chrome
except:
    from ..common import RequestsSession as _Requests, Chrome

import os
from tempfile import gettempdir
from selenium.common.exceptions import *
from selenium.webdriver import ActionChains


class CaiYunApi:
    host = 'https://caiyun.feixin.10086.cn/'


class _Common(_Requests):
    """"""


def login(*args, **kwargs):
    """__Login()的助手函数"""
    return __Login(*args, **kwargs).run()


class __Login(_Requests):
    """登录彩云"""

    def __init__(self, user='', passed='', timeout=30, retry=1):
        super().__init__(timeout, retry)
        self.f_cookie = os.path.join(gettempdir(), 'CaiYun.cookie')
        self.u, self.p = user, passed

        cookies = self.login_with_chrome(user, passed)

    def login(self):
        """登录"""
        with open(self.f_cookie) as f:
            if self.login_with_cookies(json.load(f)):
                return True
            else:
                return self.login_with_cookies(self.login_with_chrome(self.u, self.p))

    def login_with_chrome(self, u='', p=''):
        """构造浏览器登录"""
        _chrom = Chrome(pic=True)
        _chrom.get(CaiYunApi.host)
        _chrom.find_element_by_id('account').send_keys(u)
        _chrom.find_element_by_id('passwd').send_keys(p)
        _chrom.find_element_by_id('next_auto_login').click()
        ActionChains(_chrom).move_to_element(_chrom.find_element_by_id('login_btn')).click().perform()
        _n = 0
        while True:
            time.sleep(0.5)
            _n += 1
            if _chrom.current_url.endswith('/portal/index.jsp#myfile'):
                cookies = {_['name']: _['value'] for _ in _chrom.get_cookies()}
                logger.debug(cookies)
                _chrom.quit()
                return cookies

    def login_with_cookies(self, cookies: dict):
        """从cookie登录"""
        self.set_cookies(cookies)
        return self.login_verify()

    def login_verify(self):
        """登录成功的验证"""

    def run(self):
        """运行主函数"""
        return self.httpClient


class Down():
    pass


class User(_Common):
    """"""

    def __init__(self, timeout=30, retry=2):
        super().__init__(timeout, retry)


if __name__ == '__main__':
    logger.addHandler(consle_handler)  # 添加控制台

    __Login(' ', '')
