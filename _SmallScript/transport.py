#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : transport.py
@Author     : LeeCQ
@Date-Time  : 2022/9/23 23:35
"""
import socket

s_local = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # 在本地监听一个Socket
s_local.bind(('10.1.1.3', 33894))

print('端口启动')
s_remote = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # 打开一个远端 Socket
s_remote.connect(('10.1.1.4', 3389))
print('远程端口已经监听')

while True:
    s_local.send(s_remote.recv(s_remote.send(s_local.recv(1024)), 1024))
