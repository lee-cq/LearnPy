#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : _ddns.py
@Author     : LeeCQ
@Date-Time  : 2020/4/5 14:23
"""
from aliDDns_home_router_v1 import main, GetIp, Update, logger, endpoint, Logger
from time import time

_logger = Logger('AliDDns-TEST', 'DEBUG').ali(endpoint=endpoint, project='ddns', log_store='ddns').file(
    'ddns-test.log').console().get_logger

__all__ = ['main', 'GetIp', 'Update', 'logger']


def runtime(func, args=None):
    """运行时间检查"""
    __start = time()
    func() if args is None else func(args)
    return time() - __start


if __name__ == '__main__':
    _s = time()
    t = runtime(main)
    _logger.error(f'main运行时间: {t:.2f}')
    _logger.error(f'总时间：{time()-_s:.2f}')
