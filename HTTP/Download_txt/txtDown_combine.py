#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : txtDown_combine.py
@Author     : LeeCQ
@Date-Time  : 2019/12/18 20:30


合并小说章节
"""
import os, sys, traceback, time
if not sys.platform.startswith('win'):
    sys.path.extend(['/py', '/py/HTTP', '/py/sqllib'])
else:
    sys.path.extend(['c:/code/Py', ])

from HTTP.Download_txt.txtDown_sql import SQLDownTxt


class TXTCombine:
    def __init__(self, save_path=None):
        self.__sql = SQLDownTxt('book', 'book123456', 'book')
        self.save_path = save_path or './sup' if os.sys.platform.startswith('win') else '/uFile'

        os.makedirs(self.save_path, exist_ok=True)
        os.chdir(self.save_path)

    def search_book(self, name=None):
        """找书 返回全部

        :param name:
        :return:
        """
        t = self.__sql.read_db('SHOW TABLES')
        return [x for x, in t if x.lower() is not 'books']

    def combine(self, book_name):
        """合并所有的txt"""
        print(f"[{time.strftime('%H:%M:%S')}] {book_name} >> 正在从数据库获取数据...")
        result = self.__sql.select(book_name, 'title', 'body', ORDER='`idd`')
        _s = ''
        for title, body in result:
            if not body.startswith(title):   # 有时候会出现NoneType
                _s += f'{title}\n{body}\n\n'
            else:
                _s += f'{body}\n\n'
        print(f"[{time.strftime('%H:%M:%S')}] {book_name} >> 正在将数据写入磁盘...")
        with open(f'{book_name}.txt', 'w', encoding='gbk') as f:
            return f.write(_s)

    def combine_all(self):
        """"""
        print(f"[{time.strftime('%H:%M:%S')}] 获取书籍列表 >> 准备合并...")
        for name in self.search_book():
            if name not in os.listdir('.'):
                print(f"[{time.strftime('%H:%M:%S')}] {name} >> 准备合并...")
                self.combine(name)


if __name__ == '__main__':
    n = 0
    while True:
        n += 1
        try:
            a = TXTCombine()
            print(a.save_path)
            a.combine_all()
        except:
            print(f'   {n}   '.center(50, '*'))
            print(f'Error: {sys.exc_info()}')
            print(traceback.print_exc())
