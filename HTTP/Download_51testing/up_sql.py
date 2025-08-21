#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : up_sql.py
@Author     : LeeCQ
@Date-Time  : 2020/7/30 0:18
"""
from pathlib import Path
from sqllib import MyMySqlAPI
import json
from pymysql import Binary
from HTTP.Download_51testing._main_ import main_table


class T51SQL(MyMySqlAPI):
    """数据库操作"""

    def __init__(self, warning=False, **kwargs):
        self.SQL_HOST = 't.sql.leecq.xyz'  # 主机
        self.SQL_PORT = 10080  # 端口
        self.SQL_USER = 'test'  # 用户
        self.SQL_PASSWD = 'test123456'  # 密码
        self.SQL_DB = 'test'  # 数据库
        self.SQL_CHARSET = 'gb18030'  # 编码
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
        # self.TABLE_PREFIX = 't_'

    def create_table_main(self, name):
        """C"""
        _c = f"""CREATE TABLE IF NOT EXISTS `{name}`  (
  `_id` char(4) NOT NULL COMMENT 'ID: 两位单元,两位课',
  `course_name` varchar(30) CHARACTER SET gb18030 COLLATE gb18030_bin NOT NULL COMMENT '课程名称',
  `video_url` varchar(255) CHARACTER SET gb18030 COLLATE gb18030_bin NOT NULL COMMENT '视频连接地址',
  `video_key` blob NULL COMMENT '视频密匙',
  `notes_url` json NULL COMMENT '课件地址',
  PRIMARY KEY (`_id`, `course_name`) USING BTREE
) ENGINE = InnoDB CHARACTER SET = gb18030 COLLATE = gb18030_bin ROW_FORMAT = Dynamic;"""
        self.write_db(_c)

    def up_sql(self):
        """up"""
        self.create_table_main(main_table)
        for d in parse_file('./main.txt'):
            # print(d)
            if not d:
                continue
            print(d)
            _id, _name = d.pop(0).split(': ')
            _key = Path(r'C:\Users\LCQ\Desktop\keys').joinpath(_id).read_bytes()
            _video = d.pop(0)
            self.insert(table='main', ignore=True,
                        _id=_id,
                        course_name=_name,
                        video_url=_video,
                        video_key=Binary(_key),
                        notes_url=json.dumps(d)
                        )


def parse_file(_p):
    """解析文件,格式化字符串
    :param _p: Path对象
    :return
    """
    if _p.is_file():
        _s = _p.read_text(encoding='utf8').split('\n\n')
        return [i.split('\n') for i in _s]
    else:
        return -1


if __name__ == '__main__':
    # print(parse_file('./main.txt'))
    T51SQL().up_sql()