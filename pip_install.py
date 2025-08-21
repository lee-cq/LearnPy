#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : pip_install.py
@Author     : LeeCQ
@Date-Time  : 2019/12/16 14:37

"""
import os

pip = 'pip3 install '
plugs = [
    # WEB
    'requests',  # HTTP相关
    'aiohttp'  # 协程的HTTP库
    'PyExecJS',  # JS操作相关
    # 'fake_useragent'  # HTTP 随机请求头  # 不好用
    # 'WsgiDAV',  # webDAV相关插件
    'Beautifulsoup4',  # html解析库
    'lxml',  # bs4 & 插件
    # 数据存储
    'b2',  # B2 - Backblaze 插件
    # 'BitTorrent-bencode',  # BT种子解析
    'py3-bencode',
    # 数据库
    'pymysql',  # MySQL数据库
    'pymongo',  # MongoDB的Python驱动
    'DBUtils',  # 数据库连接池
    #
    'psutil',  # 网络I/O相关
    'natsort',  # 列表排序的算法
    'dnspython',  # DNS相关的驱动，处理pymongo的URI必须
    'm3u8'        # m3u8文件解析器
    # 'moviepy',  # 视屏文件合并
]
# 加密与解密相关
if os.sys.platform.startswith('win'):
    plugs.append('pycryptodome')
else:
    plugs.append('')
#

a = [p for p in plugs if os.system(pip + p)]

if not a:
    print('安装失败:', a)
else:
    print('全部安装成功：', plugs)
