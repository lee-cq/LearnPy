#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
@File Name  : auto_content.py
@Author     : LeeCQ
@Date-Time  : 2020/11/13 22:31

V1:  --2020/11/27


本模块实现GitBook的自动目录生成

1. 层级逻辑
2. README.md的逻辑
"""
from pathlib import Path
from re import findall

BASE = Path('D:/web/my_book')
TITLE = '# Summary '
F_OUTPUT = BASE / 'SUMMARY.md'

EXCLUDE_DIR = ['.git',
               '_book',
               'src',
               'node_modules',
               '.picgo',
               'my_book_html',
               'tmp'
               ]


def get_file_list(_path) -> list:
    """获取文件列表

    :return:[Path, [Path, ], ]
    """

    def _d(_dir):
        return [_d(_i) if _i.is_dir() else _i.relative_to(_path)
                for _i in _dir.iterdir()
                if _i.name not in EXCLUDE_DIR
                if _i.is_dir() or _i.suffix == '.md'
                ]

    return _d(_path)


def list_to_single(_list):
    """列表转换  嵌套 --> 单链

    :return:
    """

    def _f(__list):
        return [_f(_i) if isinstance(_i, (list, tuple)) else return_list.append(_i) for _i in __list]

    return_list = []
    _f(_list)
    return return_list


def get_summary_list() -> list:
    """获取目录的列表

    :return: []
    """
    return findall(r'\* \[(.*?)]\((.*?)\)', F_OUTPUT.read_text(encoding='utf8'))


def compare_list():
    """比对列表，消除相同，留下不一致的。

    :return:
    """
    file_list = [_i.as_posix() for _i in list_to_single(get_file_list(BASE))]
    summary_list = get_summary_list()
    summary_list_org = summary_list.copy()
    common_list = [_f for _f in file_list for _s in summary_list if _f == _s[1]]
    [file_list.remove(_i) for _i in common_list]
    [summary_list.remove(_i) for _i in summary_list_org if _i[1] in common_list]
    return file_list, summary_list


def output():
    """输出内容到文本文件"""
    with F_OUTPUT.open('a', encoding='utf8') as _f:
        _f.write(f"-------\n")
        try:
            _a, _b = compare_list()
            _f.write(f"不在列表中的  \n  {_a} \n\n")
            _f.write(f'文件不存在的： \n {_b}\n')
        except ValueError as e:
            _f.write(f'目录中可能出现了重复的引用！（{e}）')


if __name__ == '__main__':
    print(output())
