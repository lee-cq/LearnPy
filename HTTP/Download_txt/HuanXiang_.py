#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : HuanXiang_.py
@Author     : LeeCQ
@Date-Time  : 2020/8/22 14:46
"""
from Download_txt.txtDown_v2 import DownloadTXT
from sqllib import SQLiteAPI
import bs4, re, json

set_body_replace = {
    ('<太-悠悠>小说щww.taiuu.com', ''), ('全本欢迎您！ t1706231537｛太}{悠悠}小说 щww{taiuu][com}', ''),
    ('全本欢迎您！', ''), ('t1706231537', ''),
    ('｛太}{悠悠}小说', ''), ('щww{taiuu][com}', ''),
    ('搜索 幻想 小。说 网 3W点7w X点o rg 阅读御女心经最新章节', ''),
    ('***国', '***国'), ('真***', '真他妈的'),
    ('chun药', '春药'), ('全身**', '全身赤裸'), ('**的身子', '赤裸的身子'),
    ('***客栈', '悦来客栈'), ('**心经', '御女心经'), ('丰美的**', '丰美的胴体'),
    ('他妈的国', '夏脊国')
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

    def re_chapter(self, _text):
        """可重写的模块 -> <-

        :param _text: 小说页面的网页源码
        :return: 小说的章节名称，章节内容
        """
        _bs4 = bs4.BeautifulSoup(_text, 'lxml', from_encoding=self.html_encode)
        title = _bs4.select('div#mlfy_main_text > h1')[0].text
        body = '\n'.join([i.text for i in _bs4.select('div#TextContent > p')])  # 找到列表 -> str
        body = self.body_replace(body)
        return title, body.replace('\xa0', '')

    def re_catalogue(self, _text):
        """解析目录：
        :param _text: 网页源码
        :returns 书名, (url, 章节名)
        """
        # print(_text)
        _bs4 = bs4.BeautifulSoup(_text, 'lxml')
        book_name = _bs4.select('h1.booktitle')[0].text
        # 篇, 章
        _ca = [(self.url_join(i['href']), i.text) for i in _bs4.select('div#showmore01 > dd > a')]
        print(_ca)
        return book_name, _ca


if __name__ == '__main__':
    from pathlib import Path

    a = DownQuanBen(max_thread=1)
    a.run('https://www.7wx.org/xs/213660/')

