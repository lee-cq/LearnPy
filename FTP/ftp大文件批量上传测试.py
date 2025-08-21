#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : ftp大文件批量上传测试.py
@Author     : LeeCQ
@Date-Time  : 2020/1/17 20:13

"""
import sys, logging

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(fileName)s: %(funcName)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
logger.addHandler(consle_handler)  #

try:
    from FTP.FTP_client import MyFTP
except:
    from FTP_client import MyFTP
import time

if __name__ == '__main__':
    # 创建日志文件
    file_handler = logging.FileHandler(f"./大文件批量上传.log")
    file_handler.setFormatter(formatter)  # 日志文件的格式
    logger.addHandler(file_handler)  #

    host_ = 'box.u-file.cn'
    user_ = 'leecq/ufile-test'
    passwd_ = 'Fp1ta0JPi9hFgBtNgd6J2wnS0VLL08IP'
    start_time = time.time()
    with MyFTP(host=host_, user=user_, passwd=passwd_, pasv=False, debug=0) as ftp:
        ftp.set_debug(1)
        ftp.ftp.set_pasv(False)
        ftp.upload_dir('/test/BigTest/lifeAndHeart/', r'C:\Users\LCQ\Downloads\Video\lifeAndHeart')
