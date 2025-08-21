#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : sql_support.py
@Author     : LeeCQ
@Date-Time  : 2020/4/12 13:01

此模块负责数据库的初始化工作：
    1. 查看数据库的
"""
import config as _conf
from sqllib import SQLiteAPI


class FileDB:
    """数据库集成"""

    def __init__(self):
        self.db = SQLiteAPI(_conf.dbPath)

    def create_table_fileList(self):
        """创建表"""
        sql = ("name  varchar, "
               "path  varchar, "
               "md5     varchar, "
               "")
        self.db.create_table(keys=sql, table_name='FileList')
