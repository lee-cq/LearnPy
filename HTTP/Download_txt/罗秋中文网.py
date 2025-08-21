#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : xuu_xuannvjing.py
@Author     : LeeCQ
@Date-Time  : 2020/8/16 15:47
"""

from Download_txt.txtDown_v2 import DownloadTXT
from sqllib import SQLiteAPI
import bs4, re


class DownLQ(DownloadTXT):
    """下载玄女经"""

    def __init__(self, retry=5, timeout=60, max_thread=1, html_encode='utf8', debug=False, warning=False,
                 log_path=None, is_combine=True, ):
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

    def re_chapter(self, _text):
        """可重写的模块 -> <-

        :param _text: 小说页面的网页源码
        :return: 小说的章节名称，章节内容
        """
        _bs4 = bs4.BeautifulSoup(_text, 'lxml', from_encoding=self.html_encode)
        title = _bs4.select('h1.mb20 > a')[0].get('title')
        body = '\n'.join(
            [i.text.replace('\r', '').replace('\n', '').replace(' ', '')
             for i in _bs4.select('div.pt-read-text > p')])  # 找到列表 -> str
        return title, body.replace('\xa0', '')

    def re_chapter_(self, text):
        """给定文本,返回Title, body"""
        title = re.findall(r'<h1>(.*?)</h1>', text)[0]
        body = re.findall(r'</script></div>\n(.*?)</div>', text)[0]
        body = body.replace('<br />', '\n').replace('&nbsp;', ' ').replace('&quot', '"')
        return title, body

    @staticmethod
    def re_catalogue(_text):
        """解析目录："""
        _bs4 = bs4.BeautifulSoup(_text, 'lxml')
        book_name = _bs4.select('#main > div.pt-bookdetail > div > div:nth-child(1) > h1 > a')[0].text \
            .replace(' ', '').replace('\r\n', '')
        # 篇, 章

        _as = _bs4.select(
            '#main > div.clearfix > div.fl > div > div.pt-chapter-content > div:nth-child(2) > div.pt-chapter-cont-detail.full > a')
        _po = [(i.get('href'), i.get('title'),) for i in _as]
        return book_name, _po
        # return 书名, (url, 章节名)


if __name__ == '__main__':
    a = DownLQ()
    a.run('http://www.luoqiuzww.cc/novel/63235/')
