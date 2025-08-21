#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : ThunderPython.py
@Author     : LeeCQ
@Date-Time  : 2019/12/31 16:49

测试用Python脚本调用迅雷下载！
"""

from win32com.client import Dispatch

thunder = Dispatch('ThunderAgent.Agent64.1')
thunder.AddTask(url, filename)
thunder.CommitTasks()
