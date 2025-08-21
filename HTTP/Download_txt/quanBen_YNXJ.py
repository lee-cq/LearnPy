#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : quanBen_YNXJ.py
@Author     : LeeCQ
@Date-Time  : 2020/8/16 16:10
"""

from Download_txt.txtDown_v2 import DownloadTXT
from sqllib import SQLiteAPI
import bs4, re, json

set_body_replace = {
    ('<太-悠悠>小说щww.taiuu.com', ''), ('全本欢迎您！ t1706231537｛太}{悠悠}小说 щww{taiuu][com}', ''),
    ('全本欢迎您！', ''), ('t1706231537', ''),
    ('｛太}{悠悠}小说', ''), ('щww{taiuu][com}', ''),
    ('***国', '***国'), ('真***', '真他妈的'),
    ('chun药', '春药'), ('全身**', '全身赤裸'), ('**的身子', '赤裸的身子'),
    ('***客栈', '悦来客栈'), ('**心经', '御女心经'), ('丰美的**', '丰美的胴体'),
}


class DownQuanBen(DownloadTXT):
    """全本小说 taiuu.com"""

    def __init__(self, retry=5, timeout=60, max_thread=5, html_encode='gbk', debug=False, warning=False,
                 log_path=None,
                 is_combine=True):
        super().__init__(retry, timeout, max_thread, html_encode, debug, warning, log_path, is_combine)
        self.url_catalogue = 'https://www.taiuu.com/0/741/'

    def set_sql(self, *args):
        """重置SQL
        :param args: path
        """
        _sql = SQLiteAPI('./玄女.sqlite', check_same_thread=False)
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
        title = _bs4.select('div.h1title > h1')[0].text
        body = _bs4.select('div#htmlContent')[0].text  # 找到列表 -> str
        body = self.body_replace(body)
        return title, body.replace('\xa0', '')

    @staticmethod
    def re_chapter_re(text):
        """给定文本,返回Title, body"""
        title = re.findall(r'<h1>(.*?)</h1>', text)[0]
        body = re.findall(r'</script></div>\n(.*?)</div>', text)[0]
        body = body.replace('<br />', '\n').replace('&nbsp;', ' ').replace('&quot', '"')
        return title, body

    def re_catalogue(self, _text):
        """解析目录："""
        _bs4 = bs4.BeautifulSoup(_text, 'lxml')
        book_name = _bs4.select('div#info > h1')[0].text
        # 篇, 章
        _ca = [(self.url_join(i['href']), i.text) for i in _bs4.select('div.book_list > ul > li > a')]
        # print(_ca)
        return book_name, _ca
        # return 书名, (url, 章节名)


if __name__ == '__main__':
    from pathlib import Path

    a = DownQuanBen(max_thread=1)
    a.run('https://www.taiuu.com/0/741/')
    # _p = Path('./sup/list.html').read_text('gbk').replace('\xa0', '')
    # print(_p)
    # a = DownQuanBen().re_catalogue(_p)
    # print(a)
