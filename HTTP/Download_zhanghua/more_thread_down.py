#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : more_thread_down.py
@Author     : LeeCQ
@Date-Time  : 2021/12/26 15:59
"""
from concurrent.futures import ThreadPoolExecutor, wait
from threading import Lock
from requests import get, head

lock = Lock()


class Downloader():
    """"""

    def __init__(self, url, nums, file, headers={}):
        self.headers = headers
        self.url = url
        self.num = nums
        self.name = file
        r = head(self.url, headers=self.headers)
        # 若资源显示302,则迭代找寻源文件
        while r.status_code == 302:
            self.url = r.headers['Location']
            print("该url已重定向至{}".format(self.url))
            r = head(self.url, headers=self.headers)
        self.size = int(r.headers['Content-Length'])
        print('该文件大小为：{} bytes'.format(self.size))

    def down(self, start, end):
        headers = self.headers.copy()
        headers.update({'Range': 'bytes={}-{}'.format(start, end)})
        # stream = True 下载的数据不会保存在内存中
        r = get(self.url, headers=headers)
        # 写入文件对应位置,加入文件锁
        lock.acquire()
        with open(self.name, "rb+") as fp:
            fp.seek(start)
            fp.write(r.content)
            lock.release()
            # 释放锁

    def run(self):
        """启动器"""
        # 创建一个和要下载文件一样大小的文件
        fp = open(self.name, "wb")
        fp.truncate(self.size)
        fp.close()
        # 启动多线程写文件
        part = self.size // self.num
        pool = ThreadPoolExecutor(max_workers=self.num)
        futures = []
        for i in range(self.num):
            start = part * i
            # 最后一块
            if i == self.num - 1:
                end = self.size
            else:
                end = start + part - 1
            print('{}->{}'.format(start, end))
            futures.append(pool.submit(self.down, start, end))
        wait(futures)
        print('%s 下载完成' % self.name)


if __name__ == '__main__':
    _headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)",
        "Referer": "http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id=p_5f50a72de4b0158ded4e21da",
        "Accept-Language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    ss = Downloader(
        'http://1252524126.vod2.myqcloud.com/e33d04fdvodgzp1252524126/03e32b3b3701925921966213310/paqcF6IGP5kA.mp4',
        6, "7.2环的集合.mp4", headers=_headers)
    ss.run()
