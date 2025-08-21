#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 最大子列和_v1.py
@Author     : LeeCQ
@Date-Time  : 2020/6/12 10:08
"""

N = int(input())
K = input().split(' ')
K = [int(_i) for _i in K]
# print(K)


def returnMax(_a, _b):
    """返回Max"""
    if _a >= _b:
        return _a
    return _b


def listMax(_l):
    """返回一个列表的最大值"""
    _max = _l[0]
    for _i in _l[1:]:
        _max = returnMax(_max, _i)
    return _max


def listSum(_j, _n):
    """下标求和

    :param _j: 列表起始下标
    :param _n: 长度
    :return: 和
    """
    _sum = 0
    for _i in range(_j, _n + _j):
        _sum += K[_i]
        # print(_sum)
    return _sum


MAX = listMax(K)

for i in range(2, N + 1):
    SUM = list()
    for j in range(0, N - i + 1, 1):
        SUM.append(listSum(j, i))
    MAX = returnMax(listMax(SUM), MAX)

print(MAX)
