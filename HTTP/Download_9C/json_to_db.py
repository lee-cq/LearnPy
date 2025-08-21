#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : video
@Author     : LeeCQ
@Date-Time  : 2021/1/10 18:30
"""

from pathlib import Path
from json import loads as json_loads

from sqllib.common.base_sql import BaseSQL
from sqllib import MySqlAPI, SQLiteAPI


class JsonToDB:
    """将9C的JSON添加到数据库中"""
    PATH_BASE = Path(r'D:\phpstudy\WWW\9c.me\JCSQL\Home')
    SORT = [
        {"id": "0", "name": "复位字符", "type": "None"},
        {"id": "1", "name": "亚洲情色", "type": "video"},
        {"id": "2", "name": "热门女优", "type": "video"},
        {"id": "3", "name": "中文字幕", "type": "video"},
        {"id": "4", "name": "国产自拍", "type": "video"},
        {"id": "5", "name": "无码专区", "type": "video"},
        {"id": "6", "name": "伦理三级", "type": "video"},
        {"id": "7", "name": "制服师生", "type": "video"},
        {"id": "8", "name": "强奸乱伦", "type": "video"},
        {"id": "9", "name": "丝袜美腿", "type": "video"},
        {"id": "10", "name": "人妻熟女", "type": "video"},
        {"id": "11", "name": "欧美性爱", "type": "video"},
        {"id": "12", "name": "4K岛国", "type": "video"},
        {"id": "13", "name": "韩国资源", "type": "video"},
        {"id": "14", "name": "卡通动漫", "type": "video"},
        {"id": "15", "name": "人妖人兽", "type": "video"},
        {"id": "16", "name": "男同女同", "type": "video"},
        {"id": "17", "name": "VR资源", "type": "video"},
        {"id": "18", "name": "JAV高清", "type": "video"},

        {"id": "19", "name": "激情都市", "type": "book"},
        {"id": "20", "name": "家庭乱伦", "type": "book"},
        {"id": "21", "name": "青春校园", "type": "book"},
        {"id": "22", "name": "武侠虚幻", "type": "book"},
        {"id": "23", "name": "人妻熟女", "type": "book"},
        {"id": "24", "name": "强暴虐待", "type": "book"},

        {"id": "25", "name": "GIF动图", "type": "pic"},
        {"id": "26", "name": "唯美写真", "type": "pic"},
        {"id": "27", "name": "网友自拍", "type": "pic"},
        {"id": "28", "name": "露出激情", "type": "pic"},
        {"id": "29", "name": "街拍偷拍", "type": "pic"},
        {"id": "30", "name": "女优咨询", "type": "pic"},

        {"id": "31", "name": "午夜故事", "type": "radio"},
        {"id": "32", "name": "激情骚麦", "type": "radio"},
        {"id": "33", "name": "淫词艳曲", "type": "radio"},
        {"id": "34", "name": "枕边男女", "type": "radio"},

        {"id": "35", "name": "蓝光无码", "type": "bt"},
        {"id": "36", "name": "蓝光有码", "type": "bt"}
    ]
    DB_ = {'book': ['a_id', 'a_name', 'a_pic', 'a_remarks', 'a_type', 'a_time'],
           'video': ['d_id', 'd_type', 'd_name', 'd_pic', 'd_playurl', 'd_time'],
           'pic': ['a_id', 'a_name', 'a_pic', 'a_remarks', 'a_type', 'a_time'],
           'radio': ['d_id', 'd_type', 'd_name', 'd_pic', 'd_playurl', 'd_time'],
           'bt': ['d_id', 'd_type', 'd_name', 'd_pic', 'd_playurl', 'd_time'],
           }

    def __init__(self, connect=None):
        # self.sql = MySqlAPI('localhost', 3306, 'NC', 'NC123456', 'NC')
        if connect is None:
            self.sql = SQLiteAPI('./sup/9c.sqlite')
        else:
            if isinstance(connect, SQLiteAPI):
                self.sql = connect
            else:
                raise ValueError(f'connect 必须是sqllib.BaseSQL的子类')
        self.sql.set_prefix('NC21_')

    def create_table(self):
        """a"""
        for k, v in self.DB_.items():
            self.sql.create_table(cmd=[(_v, 'VARCHAR(500)') for _v in v], table_name=k, exists_ok=True)

    def read_json(self, name):
        """读取JSON文档，返回对象"""
        return json_loads(self.PATH_BASE.joinpath(f'{name}.txt').read_text(encoding='utf8'))

    def write_db(self, table, data):
        """写数据库"""
        keys = ', '.join(data[0].keys())
        values = ', '.join([' ? ' for _ in data[0].keys()])
        data_ = [[v for v in vs.values()] for vs in data]
        _cmd = f'INSERT OR IGNORE INTO `{self.sql.TABLE_PREFIX}{table}` ( {keys} ) VALUES ( {values} )'
        self.sql.write_rows(_cmd, data_)

    def main(self):
        """主方法"""
        for i in self.PATH_BASE.iterdir():
            try:
                name = i.name.split('.')[0]
                data = self.read_json(name)
                table = self.SORT[int(name)]['type']
            except:
                continue
            self.write_db(table, data)


if __name__ == '__main__':
    # sql = MySqlAPI('localhost', 3306, 'NC', 'NC123456', 'NC')
    sql = None
    j = JsonToDB(sql)
    j.create_table()
    j.main()
