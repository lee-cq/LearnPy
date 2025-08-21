#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 保留参数测试.py
@Author     : LeeCQ
@Date-Time  : 2019/12/6 19:44

"""
<<<<<<< HEAD

print(__file__)
print(__name__)

def fn1(*args):
    print(type(args), args)
    return args

def fn2(*args):
    print(type(args), args)

fn2(fn1('aa', 'bb'))
=======
>>>>>>> 0f663d9cdbaca672411c54e3f484639a12f0b328
