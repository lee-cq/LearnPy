#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : txtDown_sql.py
@Author     : LeeCQ
@Date-Time  : 2019/12/18 12:10

"""

from sqllib import MySqlAPI


class SQLDownTxt(MySqlAPI):
    """类继承"""
    def __init__(self, user, passwd, db):
        super().__init__(user, passwd, db,
                         charset='gb18030',
                         use_unicode=True,
                         host='t.sql.leecq.xyz',
                         port=10080,
                         )
