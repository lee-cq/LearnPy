#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : test
@Author     : LeeCQ
@Date-Time  : 2020/2/25 23:37

"""

from flask import Blueprint, redirect

bp_test = Blueprint('test', __name__)

@bp_test.route('/')
def index():
    return 'Hello Test!'

@bp_test.route('/a')
def a():
    return redirect(f'http://baidu.com/', 302)