#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : game_num.py
@Author     : LeeCQ
@Date-Time  : 2020/7/3 12:23
"""

from random import randint
from os import system
from time import sleep


def num_game(being, end, retry):
    """数字游戏"""
    random_num = randint(being, end)
    system("cls")
    print("*" * 20, "\n", f"游戏开始了！从{being}到{end},我允许你错{retry}次")
    in_words = ["好像快输了，加油哦:", '我都快等不及了: ', '放马过来吧:', '快点输入，别墨迹：', '我都能想象到你输了哭鼻子的样子:', '继续:', '别停下：']
    win_words = ['你赢了！', '你终于猜对了！']
    while retry:
        retry -= 1
        in_num = int(input(in_words[randint(0, len(in_words))]))
        if in_num > random_num:
            _r = '高了'
        elif in_num < random_num:
            _r = '低了'
        else:
            print("\n你赢了！")

            return 0  # 猜中了

        print(_r, f'还有{retry}次机会' if randint(0, 4) == 0 else '', end=', ')

    return -1  # 重试次数用尽


def cui():
    """CUI界面输出"""
    wight = 50
    words = ["你想玩什么难度的？", "  1. 简单", "  2. 中等", "  3. 艰难", "  4. 地狱", "  5. 自定义", "  6. 退出",
             "提示：在命令提示符下有更好的游戏体验！"
             ]
    print("*" * wight)
    print("**", "欢迎来到猜数字游戏 !".center(wight - 6), )

    for s in words:
        print("**", s.ljust(wight - 6), )

    print("*" * wight)


def level_custom(c):
    """返回自定义输入结果或者None"""

    return [(int(i.strip())) for i in input("请分别输入开始数，结束数和允许重试次数，用英文逗号隔开:").split(',')] if c == "5" else None


def level(choose):
    """难度"""
    try:
        # custom =
        lev = {  # 开始，结束，允许重试次数
            "1": (0, 9, 5),
            "2": (0, 49, 15),
            "3": (0, 99, 20),
            "4": (-99, 99, 25),
            "5": level_custom(choose),
        }
        return num_game(*lev[choose])
    except:
        if choose == "6":
            exit(0)
        return 1  # 输入格式错误
    finally:
        system("cls")


def main():
    """main"""
    system("cls")
    print("*" * 50)
    print("作者：李超群\t版本：v0.1")
    while True:
        cui()
        r = level(input("做出选择吧！少年："))

        if r < 1:
            if input("你还想玩吗?（y/n）").upper() == 'Y':
                return 0
        elif r == 1:
            print("看看你是不是出错了？？检查一下重新来过...")


if __name__ == '__main__':
    main()
