#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : wage_xlsx_to_mysql.py
@Author     : LeeCQ
@Date-Time  : 2020/11/27 21:31
"""
import os
from os import chdir
from os import path
from pathlib import Path
from shutil import copyfile

F_ORG = Path('./工资条.xlsx') if Path('./工资条.xlsx').exists() else Path('F:/工资/_工资条.xlsx')

f_wage = Path(copyfile(F_ORG, 'G-SQL.xlsx'))
if not f_wage.exists():
    print(f"文件复制失败")
    exit(1)

if __name__ == '__main__':
    try:
        pass
    finally:
        f_wage.unlink(missing_ok=True)
