#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 协程01.py
@Author     : LeeCQ
@Date-Time  : 2019/12/11 15:27

"""

import time
import asyncio

now = lambda: time.time()

codes = ['600006', '600007', '600008', '600009', '600010', '600011', '600012']


# 定义协程函数
async def do_some_work(url, count):
    t = now() - start
    str = '第{count}个URL是:{url},花了{t}秒'.format(count=count, url=url, t=t)
    # 等待2s
    #await asyncio.sleep(2)
    print(str)


start = now()

tasks = []
count = 0

for code in codes:
    url = 'http://nuff.eastmoney.com/EM_Finance2015TradeInterface/JS.ashx?id={code}1'.format(code=code)
    count += 1
    # 将需要异步执行的函数加入到tasks中
    tasks.append(asyncio.ensure_future(do_some_work(url, count)))

loop = asyncio.get_event_loop()
# 运行
loop.run_until_complete(asyncio.wait(tasks))

print('Time:', now() - start)
