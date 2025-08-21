#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : game_num.py
@Author     : LeeCQ
@Date-Time  : 2019/12/17 15:14

"""

from HTTP.common.request_class import HTTPRequests
from HTTP.Download_txt.txtDown_v2 import DownloadTXT
from sqllib.MySQL import TencentMySQL
import threading, json


class TestGBKHTML:
    def __init__(self):
        super(HTTPRequests).__init__()
        self.__sql = TencentMySQL('test', 'test123456', 'book')
        self.books = self.__sql.select_new('books', ('idd', 'name'), WHERE='downtime is not null')
        self.__sql.pooling_sql()
        self.__sql.set_use_db('test')

        self.downloadTXT = DownloadTXT(sql_user='test', sql_pw='test123456', sql_db='book')
        self.downloadTXT.set_use_db('test')

        self.http = HTTPRequests(timeout=30)

    def thread(self, url):
        """"""
        host = '/'.join(url.split('/')[:3])
        header = json.loads(open('common_param.json', encoding='utf8').read())
        _, res = self.http.get(url, header)
        if _ >= 0:
            book_name, char_list = self.downloadTXT.re_catalogue(res.text)
            self.downloadTXT._run_init_text(res.text)
            self.downloadTXT.create_txt(book_name)
            for char_url, char_name in char_list:
                page = self.http.get(host+char_url, header)
                idd = char_url.split('.')[0].split('/')[-1]
                # self.__sql.update(book_name, )

    def _db(self):
        host = 'https://www.biqumo.com'
        for idd, name in self.books:
            threading.Thread(target=self.thread, args=('/'.join((host, idd)), ), name=name)


if __name__ == '__main__':
    TestGBKHTML().thread('https://www.biqumo.com/0_37')
