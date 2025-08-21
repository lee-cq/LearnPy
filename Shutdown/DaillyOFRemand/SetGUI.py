"""
    A GUI about setting a remand.
    1. 先实现GUI；
    2. 写函数绑定；
    3. 输出到文件（允许重复调用，最后一次调用后删除日程）；
    4. 创建日程，
    5. 用RemandTk调用；
"""

import os, time
import tkinter_ as tk


class GUI_set:
    def __init__(self):
        self.root = tk.Tk()
