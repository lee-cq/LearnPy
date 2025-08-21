#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : _UT
@Author     : LeeCQ
@Date-Time  : 2021/1/10 18:30
"""
import unittest
from sqllib.common.base_sql import BaseSQL
from json_to_db import JsonToDB

__DEBUG__ = True


class TestJsonToDB(unittest.TestCase):

    def setUp(self) -> None:
        """SETUP"""
        self.j = JsonToDB()

    def tearDown(self) -> None:
        """清理"""
        for i in self.j.sql.show_tables():
            if i.upper().startswith(self.j.sql.TABLE_PREFIX) and not __DEBUG__:
                self.j.sql.drop_table(i)

    def test_01_connect(self):
        self.assertIsInstance(self.j.sql, BaseSQL)
        self.is_connected = True

    def test_02_prefix(self):
        self.assertEqual('NC21_', self.j.sql.TABLE_PREFIX)

    def test_11_read_json(self):
        a = self.j.read_json(35)
        print(a)
        print(a[1].keys())

    def test_21_create_table(self):
        self.j.create_table()

    def test_31_write_db(self):
        data = self.j.read_json(2)
        self.j.write_db('video', data)

    def test_39_delete_all(self):
        self.j.sql.delete('video', 'd_id', '2')

    def test_41_main(self):
        self.j.main()
