#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : down_list.py
@Author     : LeeCQ
@Date-Time  : 2019/12/16 18:22

"""
import sys, logging, os

if not sys.platform.startswith('win'):
    sys.path.extend([os.path.dirname(__file__), '/py', '/py/HTTP/', '/py/sqllib'])
    os.chdir(os.path.dirname(sys.argv[0]))
else:
    sys.path.extend(['C:/code/Py', 'C:/code/Py/HTTP'])

import threading
import time
from re import findall
from HTTP.Download_txt import down_txt
from HTTP.common.request_class import HTTPRequests
from HTTP.Download_txt.txtDown_sql import SQLDownTxt

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(threadName)s: %(thread)d %(filename)s > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级


class DownloadBooks:
    def __init__(self, log_path=None, html_encode='gbk',
                 timeout=30, retry=10
                 ):
        self.down_txt = down_txt(timeout=timeout,
                                 log_path=log_path,
                                 html_encode=html_encode,
                                 )
        # self.down_txt.log()
        self.request = HTTPRequests(html_encode=html_encode,
                                    timeout=timeout,
                                    retry=retry
                                    )
        self._sql = SQLDownTxt('book', 'book123456', 'book')
        self.table_name = 'books'

    def __create_table_books(self):
        cmd = (f"CREATE TABLE IF NOT EXISTS {self.table_name} ( "
               "Idd         VARCHAR(10) NOT NULL    UNIQUE     ,"  # ID
               "Name        VARcHAR(30) NOT NULL    UNIQUE     ,"  # 书名
               "Author      VARCHAR(10)                        ,"  # 作者
               "Category    VARCHAR(20)                        ,"  # 分类
               "WordNumbers VARCHAR(10)                        ,"  # 字数
               "Status      VARCHAR(10)                        ,"  # 状态
               "Date        DATETIME                           ,"  # 最后更新日期
               "Downtime    DATETIME                            "  # 下载到数据库日期
               " ) ")
        self._sql.create_table(cmd)

    @staticmethod
    def __re_books(text):
        return findall(r'<li.*?><em>.*?</em><a href="/(.*?)/">(.*?)</a><span class="rate">(.*?)</span></li>', text)

    @staticmethod
    def __re_book_info(text):
        """

        :param text:
        :return: {'作者': '萧鼎', '分类': '修真小说', '状态': '连载', '字数': '1817269', '更新时间': '2018-05-16 00:05:00'}
        """
        c = findall((r'<div class="small"><span>(.*?)</span>.*?<span>(.*?)</span>.*?<span>(.*?)</span>'
                     '<span>(.*?)</span>.*?<span class="last">(.*?)</span>'), text)[0]
        c = dict([x.split('：') for x in c])
        return c

    def books_list(self, url):
        """拉取书籍列表

        :param url:
        :return:
        """
        runtime, response = self.request.get(_url=url, header=down_txt.HEADER)
        if runtime >= 0:
            s = self.__re_books(response.text)
            idd, name, category = [x for x in zip(*s)]

            self.__create_table_books()
            n = self._sql.insert(self.table_name,
                                 ignore=True,
                                 Idd=idd,
                                 Name=name,
                                 Category=category,
                                 )
            logger.info(f'找到 {len(idd)} 本书籍；插入 {n} 条数据。')
            logger.warning(f'重复{len(idd) - len(set(idd))}')
            return n
        else:
            return -1

    def update_book_info(self, host, idd):
        """

        :param host:
        :param idd:
        :return:
        """
        url = '/'.join((host, idd))
        _, response = self.request.get(url, down_txt.HEADER)
        if _ >= 0:
            info = self.__re_book_info(response.text)
            logger.info(info)
            self._sql.update(self.table_name, where_key='idd', where_value=idd,
                             Author=info['作者'],
                             Status=info['状态'],
                             Date=info['更新时间'],
                             WordNumbers=str(info['字数'])
                             )
            return 0, response.text
        else:
            return -1, ''

    def detection_complete(self, book_name: str):
        """检测下载是否完整"""
        s = self._sql.select(book_name, 'idd', WHERE='body is null')
        if len(s) <= 1:
            self._sql.update(self.table_name, 'name', book_name,
                             Downtime=time.strftime('%Y-%m-%d %H:%M:%S')
                             )

    def run(self):
        url = 'https://www.biqumo.com/rank.html'
        logger.info(f'正在拉取{url}处的小说列表...')
        host = '/'.join(url.split('/')[:3])

        if self.books_list(url) is not 0:
            logger.error('书籍列表拉取失败，目标网站可能无法房访问')
            raise Exception('书籍列表拉取失败，目标网站可能无法房访问')

        book_list = self._sql.select_new(self.table_name, ('idd', 'name'), WHERE='DownTime is null')
        # print(book_list)
        logger.info(f'已经成功从数据库获取到未下载的书籍列表的idd[{len(book_list)}]个...')

        for idd, name in book_list:
            _, text = self.update_book_info(host, idd)
            if _ >= 0:
                self.down_txt.run_with_text(host, text)
                threading.Thread(target=self.detection_complete, args=(name,)).start()
        return 0

    def show_table(self):
        return self._sql.read_db('show DATABASE')


if __name__ == '__main__':
    a = DownloadBooks(html_encode='gbk', )
    a.run()
    #         res = a.run()
    # while True:
    #     try:
    #         a = DownloadBooks(html_encode='gbk', )
    #         # a.run()
    #         res = a.run()
    #         print(res)
    #     except:
    #         pass
