#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : xuu_xuannvjing.py
@Author     : LeeCQ
@Date-Time  : 2020/8/16 15:47
"""
import os

from Download_txt.txtDown_v2 import DownloadTXT
from sqllib import SQLiteAPI
import bs4, re


class DownXUU(DownloadTXT):
    """下载玄女经"""

    def __init__(self, retry=5, timeout=60, max_thread=5, html_encode='utf8',
                 debug=True, warning=False, log_path=None, is_combine=True,
                 sql_user='book', sql_pw='book123456', sql_db='book'):
        super().__init__(retry, timeout, max_thread, html_encode, debug, warning, log_path, is_combine)

    def set_sql(self, *args):
        """重置SQL
        :param args: path
        """
        _sql = SQLiteAPI('./books.sqlite', check_same_thread=False)
        self.sql = _sql
        return _sql

    def create_txt(self, table_name):
        """创建数据库"""
        _c = (f"CREATE TABLE IF NOT EXISTS `{table_name}` ( "
              f"idd     INT(10)     NOT NULL    UNIQUE, "
              f"url     VARCHAR(50)     NOT NULL    UNIQUE, "
              f"title   VARCHAR(99), "
              f"body    VARCHAR(16000)"
              f" ) ")
        return self.sql.write_db(_c)

    def re_chapter_(self, _text):
        """可重写的模块 -> <-

        :param _text: 小说页面的网页源码
        :return: 小说的章节名称，章节内容
        """
        _bs4 = bs4.BeautifulSoup(_text, 'lxml', from_encoding=self.html_encode)
        title = _bs4.select('div.dirwraps > h1')[0].text
        body = _bs4.select('div.content')[0].text  # 找到列表 -> str
        return title, body.replace('\xa0', '')

    def re_chapter(self, text):
        """给定文本,返回Title, body"""
        title = re.findall(r'<h1>(.*?)</h1>', text)[0]
        body = re.findall(r'</script></div>\n(.*?)</div>', text)[0]
        body = body.replace('<br />', '\n').replace('&nbsp;', ' ').replace('&quot', '"')
        return title, body

    @staticmethod
    def re_catalogue(_text):
        """解析目录："""
        _bs4 = bs4.BeautifulSoup(_text, 'lxml')
        book_name = _bs4.select('div.dirwraps > h1')[0].text
        # 篇, 章
        _ps = [i.text for i in _bs4.select('div.dirtitone > h2')]
        _po = [re.findall('<a href="(.*?)" target="_blank">(.*?)</a>', str(i)) for i in
               _bs4.select('div.clearfix > ul')]
        _ps.pop(0), _po.pop(0)
        _pt = [[(_i, ' '.join([i, _j])) for _i, _j in j] for i, j in zip(_ps, _po)]
        __p = []
        __p += [j for i in _pt for j in i]
        return book_name, __p
        # return 书名, (url, 章节名)


if __name__ == '__main__':
    proxies = {
        'http': 'http://127.0.0.1:7890',
        'https': 'http://127.0.0.1:7890'
    }
    os.environ['http_proxy'] = 'http://127.0.0.1:7890'
    os.environ['https_proxy'] = 'http://127.0.0.1:7890'

    # print(os.getenv('http_proxy'))
    a = DownXUU()
    a.run('http://www.uuxs5.cc/r5207/')
