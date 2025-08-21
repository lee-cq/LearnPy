#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : test.py
@Author     : LeeCQ
@Date-Time  : 2020/7/3 15:49
"""
import abc


class Instrument(abc.ABC):
    """乐器的抽象类"""

    @abc.abstractmethod
    def play(self):
        """乐器的播放抽象"""
        pass


class Piano(Instrument):
    """tutu"""

    def play(self):
        """弹钢琴"""
        print("弹钢琴!")


class Violin(Instrument):
    """lh"""

    def play(self):
        """拉小提琴"""
        print("拉小提琴")


def testPlay():
    """测试play"""
    Violin().play()
    Piano().play()


testPlay()
