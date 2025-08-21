#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : logger.py
@Author     : LeeCQ
@Date-Time  : 2020/3/15 18:30
"""

import sys, os
from aliyun.log import QueuedLogHandler

sys.path.append(os.path.abspath('.'))
ENDPOINT_CD = 'cn-chengdu.log.aliyuncs.com'
ENDPOINT_ZJK = 'cn-zhangjiakou.log.aliyuncs.com'

AS_ID = '***'
AS_KEY = '***'
PROJECT = 'ali-ddns'
LOG_STORE = "test"

import logging


# logger = logging.getLogger("Test")  # 创建实例
# 阿里云日志
# ali_handler = QueuedLogHandler(end_point=ENDPOINT_CD, access_key_id=AS_ID, access_key=AS_KEY, project=project,
#                                log_store=logStore)
# ali_handler.setFormatter(logging.Formatter("%(message)s"))  # 日志文件的格式
# logger.setLevel(logging.DEBUG)  # 设置日志文件等级
# logger.addHandler(ali_handler)
# # 控制台日志
# terminal_handler = logging.StreamHandler(sys.stdout)
# terminal_handler.setFormatter(logging.Formatter(
#     "[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")


class Logger:
    """logger的封装"""
    ENDPOINT_CD = 'cn-chengdu.log.aliyuncs.com'
    ENDPOINT_ZJK = 'cn-zhangjiakou.log.aliyuncs.com'

    AS_ID = '***'
    AS_KEY = '***'
    project = 'ali-ddns'
    logStore = "test"

    def __init__(self, name, level):
        self.logger = logging.getLogger(name)  # 创建实例
        self.level = level if isinstance(level, int) else level.upper()
        self.logger.setLevel(self.level)  # 设置日志文件等级
        self.formatter = {'row': '[%(asctime)s] %(message)s',
                          'simple': '[%(name)s %(asctime)s] <%(funcName)s: %(lineno)d > [%(levelname)s] %(message)s',
                          }

    def set_formatter(self, name, formatter):
        """添加自定义的格式"""
        self.formatter.update({name: formatter})

    @property
    def get_logger(self):
        """获取日志句柄"""
        return self.logger

    def ali(self, endpoint, project, log_store, formatter='row', level: (str, int) = None):
        """ali"""
        _handler = QueuedLogHandler(end_point=endpoint, access_key_id=self.AS_ID, access_key=self.AS_KEY,
                                    project=project, log_store=log_store)
        _handler.setLevel(level or self.level)
        _handler.setFormatter(logging.Formatter(self.formatter[formatter]))  # 日志文件的格式
        self.logger.addHandler(_handler)
        return self

    def console(self, formatter='simple', level: (str, int) = None):
        """控制台句柄添加"""
        _handler = logging.StreamHandler(sys.stdout)
        _handler.setLevel(level or self.level)
        _handler.setFormatter(logging.Formatter(self.formatter[formatter]))
        self.logger.addHandler(_handler)
        return self

    def file(self, file_name, formatter='simple', level: (str, int) = None):
        """添加文件句柄"""
        _handler = logging.FileHandler(file_name)
        _handler.setFormatter(logging.Formatter(self.formatter[formatter]))
        _handler.setLevel(level or self.level)
        self.logger.addHandler(_handler)
        return self


if __name__ == '__main__':
    logger = Logger('TEST', 'debug').console().file('.test.log').ali(ENDPOINT_ZJK, 'ddns', 'test').get_logger

    logger.debug('debug')
    logger.info('*****info ******')
    logger.warning('*****waring******')
    logger.error('错误')
