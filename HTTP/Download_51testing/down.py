#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : down.py
@Author     : LeeCQ
@Date-Time  : 2020/7/30 0:57
"""
# from HTTP.Download_51testing.up_sql import T51SQL
from m3u8down import M3U8
# from HTTP.Download_51testing._main_ import *
from pathlib import Path
from os import system
import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.INFO)  # 设置日志文件等级

main_table = 'main'
base_dir = 'D:\\Desktop\\movie_tmp'
keys = 'D:\\Desktop\\keys'
down_list = 'D:\\Desktop\\movie_tmp\\m3u8_down.txt'


def get_path(_p):
    """返回Path对象"""
    return _p if isinstance(_p, Path) else Path(_p)


class T51Down:
    """下载"""

    def __init__(self, conf_file, key_dir, _base_dir='.'):
        self.key_dir = get_path(key_dir)
        self.conf_file = get_path(conf_file)
        self.base_dir = _base_dir

        # self.sql = T51SQL()

    # def read_db(self):
    #     """读取数据库"""
    #     return self.sql.select_new(
    #         main_table,
    #         ['`_id` as "id"', '`course_name` as "name"', '`video_url` as "url"', '`video_key` as "key"'],
    #         result_type=dict
    #     )

    def parse_file(self):
        """解析文件,格式化字符串

        :return 文件包含的所有课程信息列表
        """
        _p = self.conf_file
        if _p.is_file():
            _s = _p.read_text(encoding='utf8').split('\n\n')
            return [i.split('\n') for i in _s]
        else:
            return -1

    def parse_course(self):
        """解析每一个课程"""
        for d in self.parse_file():
            _id, _name = d.pop(0).split(': ')
            _key = self.key_dir.joinpath(_id).read_bytes()
            _video = d.pop(0)
            yield {"id": _id,
                   "name": _name,
                   "url": _video,
                   "key": _key
                   }

    def down(self):
        """Down"""
        for i in self.parse_course():
            print(f"准备下载{i['name']}")
            try:
                m = M3U8(i['url'],
                         local_root=self.base_dir,
                         save_name=f"{i['id']}-{i['name']}",
                         debug_level=3,
                         key=i['key'],
                         threads=5
                         )
                m.run()
            except (Exception, ValueError) as e:
                system(f'echo {e} >> {self.base_dir}/error.log')
                print(e)


def down(url, path, name):
    """下载"""
    M3U8(url, local_root=path, save_name=name).run(clear=True)


if __name__ == '__main__':
    logger.addHandler(consle_handler)
    T51Down(conf_file=down_list,
            key_dir=keys,
            _base_dir=base_dir).down()
