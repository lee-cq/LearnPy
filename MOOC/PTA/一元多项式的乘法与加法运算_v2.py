#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 一元多项式的乘法与加法运算_v2.py
@Author     : LeeCQ
@Date-Time  : 2020/7/3 19:13
"""


def pop(l):
    try:
        return l.pop(0), l.pop(0)
    except:
        return 0, 1


def add(input1, input2):
    """相加算法"""
    SUM = []
    # print(input1, input2)
    sum1, sum2 = input1.pop(0), input2.pop(0)
    if sum1 < sum2: input1, input2 = input2, input1
    a1, a2 = pop(input1)
    b1, b2 = pop(input2)

    while input1 or input2:
        if a2 > b2:
            SUM += [a1, a2]
            a1, a2 = pop(input1)
        elif a2 < b2:
            SUM += [b1, b2]
            b1, b2 = pop(input2)
        else:
            SUM += [a1 + b1, a2]
            a1, a2 = pop(input1)
            b1, b2 = pop(input2)
    SUM += [a1, a2] if a1 != 0 and a2 != 1 else [] + [b1, b2] if b1 != 0 and b2 != 1 else []
    return SUM


def mul(input1, input2):
    """相乘算法"""
    input1 = [(input1[i], input1[i + 1]) for i in range(1, len(input1) - 1, 2)]
    input2 = [(input2[i], input2[i + 1]) for i in range(1, len(input2) - 1, 2)]
    _d = dict()
    _l = [(a1 * b1, a2 + b2) for a1, a2 in input1 for b1, b2 in input2]
    # print(_l)
    for a, b in _l:
        if b in _d.keys():
            a += _d[b]
        _d[b] = a
    return {_d[b]: b for b in sorted(_d, reverse=True) if b != 0}.items()


if __name__ == '__main__':
    l1 = [int(i) for i in input().replace('  ', ' ').split(' ')]
    l2 = [int(i) for i in input().replace('  ', ' ').split(' ')]

    print(' '.join([' '.join([str(i), str(j)]) for i, j in mul(l1, l2)]))
    print(' '.join([str(i) for i in add(l1, l2)]))
