#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : rename.py
@Author     : LeeCQ
@Date-Time  : 2020/8/1 16:59
"""
import sys

sys.path.append('.')
from Download_51testing._main_ import *
from pathlib import Path
from Download_51testing.up_sql import T51SQL

sql = T51SQL()
sql.update(main_table, '_id', '0103', course_name='测试概论03')
_map = {j: i for i, j in sql.select('main', '_id', 'course_name')}
f = Path('./rename.txt').open('w', encoding='gbk')
print(_map)
f.write(f'cd {base_dir}\n')
base_dir = Path(base_dir)
ls = base_dir.iterdir()
for i in ls:
    _id = _map[i.name.split('.')[0]]
    # i.rename(i.parent / f'{_id}-{i.name}')
    f.write(f'rename {i.name} {_id}-{i.name}\n')
