#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 数字黑洞.py
@Author     : LeeCQ
@Date-Time  : 2020/7/31 20:31
"""
import random, time

l = [random.randint(0, 9) for i in range(4)]



def fore(_l):
    _l = [str(i) for i in _l]
    small = ''.join(sorted(_l, reverse=False))
    smell = int(small)
    big = int(''.join(sorted(_l, reverse=True)))
    new = big - smell
    print(f"{big} - {small} = {new}")
    time.sleep(1)
    fore(int_list(new))


def int_list(_n):
    """i"""
    _n = str(_n)
    return _n[0], _n[1], _n[2], _n[3]


if __name__ == '__main__':
    num = 0
    fore(l)
