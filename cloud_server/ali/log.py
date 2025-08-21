#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : log.py
@Author     : LeeCQ
@Date-Time  : 2020/3/22 13:47
"""
# from aliyun.log import QueuedLogHandler
from aliyun.log.logclient import LogClient
from cloud_server.ali.common import log_key
import logging.config
import logging
import time
import dateparser_data

logging.config.fileConfig('./logger.conf')  # 配置文件
logger = logging.getLogger('sls')
logger.info(f'Holle AliLog at {time.strftime("%X")}')
logger.debug(f'This is a DEBUG Logger at {time.strftime("%X")} ')
logger.error(f'This is a ERROR Logger at {time.strftime("%X")}')

client = LogClient('cn-zhangjiakou.log.aliyuncs.com', **log_key, )
a = client.get_log_all('ddns', 'test', '3天前', 'now')
print(a)
