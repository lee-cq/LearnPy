#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : func.py
@Author     : LeeCQ
@Date-Time  : 2020/4/12 23:16
"""
from hashlib import md5 as _md5
from os import popen as _popen
from powershell import PowerShell as _PowerShell


def md5_lump(file, size=10240):
    """过去文件的最后10kb的MD5"""
    with open(file, 'rb') as fb:
        try:
            fb.seek(size, 2)
            _b = fb.read()
        except OSError:
            _b = fb.read()
    return _md5(_b).hexdigest()


def md5_all(file):
    """创建一个文件的MD5值， 返回MD5"""
    _m = _md5()
    with open(file, 'rb') as fb:
        while True:
            _data = fb.read(20480)
            if not _data: break
            _m.update(_data)
    return _m.hexdigest()


def create_hard_link(filename, target):
    """创建硬链接"""

    return _popen(f'mklink /H {filename} {target}').read()


def create_quick_link(filename, target, arguments=None, description=None, icon=None, working_directory=None):
    """创建Windows快捷方式"""
    arguments = '' if arguments is None else f'$shortcut.Arguments = "{arguments}"\n'
    description = '' if description is None else f'$shortcut.Description = "{description}"\n'
    icon = '' if icon is None else f'$shortcut.IconLocation = "{icon}"\n'
    working_directory = '' if working_directory is None else f'$shortcut.WorkingDirectory = "{working_directory}"'
    ps_cmd = ('$shell = New-Object -ComObject WScript.Shell\n'
              f'$shortcut = $shell.CreateShortcut("{filename}")' '\n'  # 快捷方式位置
              f'$shortcut.TargetPath = "{target}"\n'  # 快捷方式的目标
              f'{arguments + description + icon + working_directory}'
              '$shortcut.Save()\n'
              )
    with _PowerShell('gbk') as ps:
        return ps.run(ps_cmd)


if __name__ == '__main__':
    pass
