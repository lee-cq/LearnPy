#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : up.py
@Author     : LeeCQ
@Date-Time  : 2020/7/27 10:57
"""
from pymysql import Binary
from pathlib import Path
from HTTP.Download_FanDengReader import FDSQL
from sqllib import MyMySqlAPI


class LocalSQL(MyMySqlAPI):
    """本地数据库"""

    def __init__(self, warning=False, dev=True, **kwargs):
        self.SQL_HOST = 'localhost'  # 主机
        self.SQL_PORT = 3306  # 端口
        self.SQL_USER = 'FDReader'  # 用户
        self.SQL_PASSWD = 'FDReader123456'  # 密码
        self.SQL_DB = 'FDReader'  # 数据库
        self.SQL_CHARSET = 'gb18030'  # 编码
        if dev:
            self.SQL_USER = 'test'  # 用户
            self.SQL_PASSWD = 'test123456'  # 密码
            self.SQL_DB = 'test'  # 数据库
        super().__init__(host=self.SQL_HOST,
                         port=self.SQL_PORT,
                         user=self.SQL_USER,
                         passwd=self.SQL_PASSWD,
                         db=self.SQL_DB,
                         charset=self.SQL_CHARSET,
                         warning=warning,
                         read_timeout=120,
                         **kwargs
                         )
        self.TABLE_PREFIX = 'FD_'


class UpMP3:
    """上传MP3"""

    def __init__(self, base_dir, dev=True):
        self.base_dir, self.dev = base_dir, dev
        self.sql = LocalSQL(dev)
        self.create_table_mp3()

    def create_table_mp3(self):
        """创建表MP3"""
        _c = ("bookId int(5) PRIMARY KEY, "
              "BookName  varchar(50) , "
              "mp3  LONGBLOB"
              )
        self.sql.create_table(_c, table_name='mp3')

    def up_mp3(self, path):
        """上传MP3"""
        book_id, book_name = path.name.split('.')[0].split('-')
        print(book_id, book_name)
        # self.sql.insert('mp3', bookId=book_id, bookName=book_name)
        # self.sql.write_db(f"# UPDATE FD_mp3 set `mp3`=%s where bookId == {book_id}", Binary(path.read_bytes()))
        self.sql.write_db(f'INSERT INTO FD_mp3 (bookId, bookName, mp3) value (%s, %s, %s)', (book_id, book_name, Binary(path.read_bytes())))

    def run(self):
        """MAIN"""
        n = 0
        for m in Path(self.base_dir).glob('*.mp3'):
            n += 1
            print(f'正在上传第{n}个: {m}')
            self.up_mp3(m)


if __name__ == '__main__':
    _base_dir = r'F:\FDReader\mp3'
    UpMP3(_base_dir).run()
