#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : FD_helper
@Author     : LeeCQ
@Date-Time  : 2020/2/21 13:29

"""
from sqllib import TencentMySQL, SQLiteAPI

ten_sql = TencentMySQL('test', 'test123456', 'test')

r = ten_sql.select_new('test', ['*'], result_type=dict)
print(r)