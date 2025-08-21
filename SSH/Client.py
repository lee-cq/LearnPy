#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : Client.py
@Author     : LeeCQ
@Date-Time  : 2021/1/7 0:01
"""

from paramiko.client import SSHClient as _SSHClient, AutoAddPolicy


class SSHClient:
    """SSH客户端的封装"""

    def __init__(self, host, port=22, user=None, passwd=None, pub_key=None):
        self.host = host
        self.port = port
        self.user = user
        self.passwd = passwd
        self.pub_key = pub_key

        self.client = _SSHClient()
        self.client.set_missing_host_key_policy(AutoAddPolicy())
        self.client.connect(self.host, self.port, self.user, key_filename=self.pub_key, password=self.passwd)

    def exec(self, cmd):
        """执行一个指令并返回字符串"""
        _i, _o, _e = self.client.exec_command(cmd)
        return _o.read().decode(), _e.read().decode()


if __name__ == '__main__':
    _cli = SSHClient('a.leecq.cn', user='lcq', passwd='Qaz123456.')
    a = _cli.exec('cat /etc/passwd')
    print(a)
