#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : app
@Author     : LeeCQ
@Date-Time  : 2020/2/18 12:48

"""
from flask import Flask
try:
    from HTTP.server_api.FDReader import map_FD
    from HTTP.server_api.test import bp_test
except ImportError:
    from .FDReader import map_FD
    from .test import bp_test


app = Flask(__name__)
app.register_blueprint(map_FD)  # 注册蓝图
app.register_blueprint(bp_test, url_prefix='/test/')


@app.route('/')
def index():
    return 'Hello Flask!'


app.run(host='127.0.0.1', debug=True)
app.run(host='::1', debug=True)
# app.run()