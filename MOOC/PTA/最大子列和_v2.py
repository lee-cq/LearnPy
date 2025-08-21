#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 最大子列和_v2.py
@Author     : LeeCQ
@Date-Time  : 2020/6/12 11:11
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


MAX = K[0]
for i in range(0, N):
    SUM = K[i]
    MAX = returnMax(MAX, SUM)
    for j in range(i+1, N):
        SUM += K[j]
        MAX = returnMax(MAX, SUM)
print(MAX)
