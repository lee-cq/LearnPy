#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : err
@Author     : LeeCQ
@Date-Time  : 2020/2/28 21:35

"""


class FDError(Exception):
    """樊登读书的基本错误类型"""

class LoginError(FDError):
    """登录错误"""


class ReaderError(FDError):
    """樊登读书的基本类型"""


class InitiativeException(ReaderError):
    """主动出发的异常"""
    pass


class HTTPError(ReaderError):
    """HTTP请求过程中的错误"""


class BooksListError(ReaderError):
    """列出书籍列表错误"""


#
class ZhiXingError(FDError):
    """智行的基本错误"""


class AlbumsListError(ZhiXingError):
    """列出课程列表错误"""
