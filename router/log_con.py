#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : log_con.py
@Author     : LeeCQ
@Date-Time  : 2020/3/22 20:07
"""

import logging.config
import logging.handlers as _handlers
import pathlib
import time
from router.logger import Logger
logger = Logger('LogSizeTest', 'debug').console().get_logger
# logging.config.fileConfig('./conf/log-aliDDns.conf')  # 配置文件
# logger = logging.getLogger('AliDDns')
# logging.basicConfig()
# _handlers.RotatingFileHandler()
log_root = pathlib.Path("D:/log/test")
log_root.mkdir(exist_ok=True)

# RF1
f_rotating = log_root / 'rotating'
f_rotating.mkdir(exist_ok=True)
f_rotating1 = f_rotating / 'rotating_no-back.log'
rotating_handler = _handlers.RotatingFileHandler(f_rotating1.as_posix(), maxBytes=202400, backupCount=1)
rotating_handler.setFormatter(logging.Formatter(
    "[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s"))
logger.addHandler(rotating_handler)
# RF2
f_rotating2 = f_rotating / 'rotating_bak-5.log'
rotating_handler = _handlers.RotatingFileHandler(f_rotating2.as_posix(), maxBytes=102400, backupCount=5)
rotating_handler.setFormatter(logging.Formatter(
    "[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s"))
logger.addHandler(rotating_handler)

# TRF
f_timeRotating = log_root / 'timeRotating'
f_timeRotating.mkdir(exist_ok=True)
f_rft1 = f_timeRotating / 'RFT.log'
timeRotating = _handlers.TimedRotatingFileHandler(f_rft1.as_posix(), when='D', backupCount=5)
timeRotating.setFormatter(logging.Formatter(
    "[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s"))
logger.addHandler(timeRotating)


for x in pathlib.Path('C:/Desktop.old/庆余年.txt').read_text(encoding='ansi', errors='replace').splitlines():
    # logger.info(f'Holle AliLog at {time.strftime("%X")}')
    # logger.debug(f' This is a DEBUG Logger at {time.strftime("%X")}')
    # logger.error(f'This is a ERROR Logger  at {time.strftime("%X")}')
    logger.error(f'[{time.strftime("%X")}] {str(x)}')
    time.sleep(0.001)

