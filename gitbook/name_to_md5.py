#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : name_to_md5.py
@Author     : LeeCQ
@Date-Time  : 2020/11/28 21:44

将文件名转化为MD5
"""

from os import system
import hashlib
from pathlib import Path

BASE_TARGET = Path('D:/web/my_book_src')
WORK = [(Path('D:/抖音视频'), BASE_TARGET / 'tiktok'),
        (Path('D:/金典广告.mp4'), BASE_TARGET / 'other'),
        ]


def get_file_list(_path: Path) -> list:
    """获取文件列表, 单链

    :return:[Path, Path, ]
    """
    return_list = []

    def _d(_dir):
        return [_d(_i) if _i.is_dir() else _i.absolute()
                for _i in _dir.iterdir()
                ]

    def _f(__list):
        return [_f(_i) if isinstance(_i, (list, tuple)) else return_list.append(_i) for _i in __list]

    if _path.is_dir():
        _f(_d(_path))
    elif _path.is_file():
        return_list = [_path]
    else:
        raise FileExistsError('{} is Not a DIR or FILE'.format(_path.as_posix()))
    return return_list


def get_md5_from_file(_file: Path) -> str:
    """取得一个文件的Md5

    :param _file: Path 文件
    :return: Md5 Str
    """
    if _file.is_dir():
        raise ValueError("Need a file Not Dir {}".format(_file.as_posix()))

    _m = hashlib.md5()
    with _file.open('rb') as fb:
        while True:
            _data = fb.read(20480)
            if not _data:
                break
            _m.update(_data)
    return _m.hexdigest()


def mklink(filename: (Path, str), linkname: Path or str, link_type='H'):
    """创建硬链接

    :param filename:
    :param linkname:
    :param link_type:
    :return:
    """
    _cmd = 'mklink /{} "{}" "{}"'.format(
        link_type,
        linkname.as_posix() if isinstance(linkname, Path) else linkname,
        filename.as_posix() if isinstance(filename, Path) else filename
    )
    print(_cmd)
    return system(_cmd)


def main(_work):
    """Main"""
    for orgs, tar in _work:
        tar: Path
        tar.mkdir(exist_ok=True)
        for org in get_file_list(orgs):
            org: Path
            _md5 = get_md5_from_file(org)
            _suffix = org.suffix
            link_name = tar.joinpath(_md5 + _suffix)
            if not link_name.exists():
                mklink(org, link_name)


def test():
    org = Path('D:/中国机长1080P.mp4')
    tar = Path('D:/test')
    for i in range(200):
        mklink(org, tar / f"{i}".rjust(3, '0'))


if __name__ == '__main__':
    test()
    # for i in get_file_list(WORK[0][0]):
    #     print(i, type(i), get_md5_from_file(i))
