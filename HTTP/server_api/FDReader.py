#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : FDReader
@Author     : LeeCQ
@Date-Time  : 2020/2/18 12:48

"""
from flask import blueprints, redirect, url_for

map_FD = blueprints.Blueprint('FDReader', __name__, url_prefix='/FDReader/')


@map_FD.route('/')
def index():
    return 'Hello FDReader!'


@map_FD.route('/<book>/<file>')
def replace_m3u8(book, file):
    """重定向到m3u8的ts文件"""
    return redirect(f'http://baidu.com/?{book}&{file}', 302)


@map_FD.route('/mp3/<name>')
def replace_mp3(name):
    pass
