#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : powershell.py
@Author     : LeeCQ
@Date-Time  : 2020/4/12 11:09
"""
import os
from glob import glob
import subprocess as sp


class PowerShell:
    """PowerShell调用封装"""

    def __init__(self, coding):
        cmd = [self._where('PowerShell.exe'),
               # "powershell",
               "-NoLogo", "-NonInteractive",
               "-Command", "-"
               ]
        startupinfo = sp.STARTUPINFO()
        startupinfo.dwFlags |= sp.STARTF_USESHOWWINDOW
        self.popen = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.STDOUT, startupinfo=startupinfo)
        self.coding = coding

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.popen.kill()

    def run(self, cmd, timeout=10):
        """RUN: input cmd , output """
        b_cmd = cmd.encode(encoding=self.coding)
        try:
            b_outs, errs = self.popen.communicate(b_cmd, timeout=timeout)
            # self.popen.kill()
        except sp.TimeoutExpired:
            self.popen.kill()
            raise RuntimeError('Power Shell Timeout！cmd: %s' % cmd)

        return b_outs.decode(encoding=self.coding), errs

    @staticmethod
    def _where(filename, dirs=None, env="PATH"):
        """Find file in current dir, in deep_lookup cache or system path"""
        dirs = [] if dirs is None else dirs
        dirs = [dirs] if isinstance(dirs, (list, tuple)) else dirs
        if glob(filename):
            return filename
        paths = [os.curdir] + os.environ[env].split(os.path.pathsep) + dirs
        try:
            return next(os.path.normpath(match)
                        for path in paths
                        for match in glob(os.path.join(path, filename))
                        if match
                        )
        except (StopIteration, RuntimeError):
            raise FileNotFoundError("File Not Found: %s".format(filename))


if __name__ == '__main__':
    ps = PowerShell('gbk')
    ps_cmd = ("$shell = New-Object -ComObject WScript.Shell\n"
              r'$shortcut = $shell.CreateShortcut("C:\Users\LCQ\Desktop\calc.lnk")' '\n'  # 快捷方式位置
              '$shortcut.TargetPath = "calc.exe"\n'  # 快捷方式的目标
              '$shortcut.Save()\n')
    import time

    a = time.time()
    print(ps.run(ps_cmd))
    print(time.time() - a)
