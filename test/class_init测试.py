#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : class_init测试.py
@Author     : LeeCQ
@Date-Time  : 2019/12/6 17:29

"""
<<<<<<< HEAD


class AA:
    def __init__(self, a):
        print('This is AA.', a)

class BB(AA):
    def __init__(self, a):
        print('BB', a)
        super().__init__(a)

    def p(self):
        print('This is BB.p()')

print(BB('arg').p())
=======
>>>>>>> 0f663d9cdbaca672411c54e3f484639a12f0b328
