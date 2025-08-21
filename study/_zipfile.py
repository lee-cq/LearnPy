#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : _zipfile.py
@Author     : LeeCQ
@Date-Time  : 2019/12/21 23:48

"""
import zipfile, os

# os.makedirs('./sup', exist_ok=True)
with zipfile.ZipFile('/uFile/199801', 'w') as a:
    for dir, _, files in os.walk('../sqllib'):
        for f in files:
            a.write(dir+'/'+f)


def remove_dir(dir_):
    try:
        os.rmdir(dir_)
    except OSError:
        for item in os.listdir(dir_):
            new_ = (dir_ + '/' + item).replace('//', '/').replace(r'\/', '/')
            if os.path.isdir(new_):
                remove_dir(new_)
            else:
                os.remove(new_)
    finally:
        os.rmdir(dir_)


# remove_dir('./sup')
