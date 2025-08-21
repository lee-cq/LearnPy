#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@Time   : 2019/11/28 10:32
@Author : LeeCQ
@File Name: Mzitu_delDB.py
"""

from HTTP.Download_Mzitu.Mzitu_db import MzituDB


def select(url):
    return MzituDB().view_column('mzitu', 'DOWNLOAD', WHERE=f'ALBUM_URL="{url}"')


def del_table(name):
    try:
        MzituDB().del_table(name)
    except:
        pass


if __name__ == '__main__':
    print(select('https://www.mzitu.com/198560'))
