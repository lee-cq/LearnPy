#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : FD_v1.py
@Author     : LeeCQ
@Date-Time  : 2020/1/12 22:29

爬取地址：https://www.kuaidaili.com/free/intr/ 快代理
        https://www.kuaidaili.com/free/inha/
        https://www.xicidaili.com/nn/           西祠
        https://www.xicidaili.com/nt/
        https://www.xicidaili.com/wn/
        https://www.xicidaili.com/wt/
        https://www.qydaili.com/free/

API：http://www.89ip.cn/tqdl.html?api=1&num=30&port=&address=&isp=
"""
import sys, logging
# import time

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(threadName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

import telnetlib, requests
import threading

from sqllib.MySQL import TencentMySQL


class SQLProxyIP(TencentMySQL):
    def __init__(self, user=None, passwd=None, db=None, **kwargs):
        user = user or 'single'
        passwd = passwd or 'single123456'
        db = db or 'single'
        super().__init__(user, passwd, db, **kwargs)


def detection_ip(ip: str, port=None) -> bool:
    """"""
    if ip.find(':') is not -1:
        if port is None:
            ip, port = ip.split(':')
        else:
            ip = ip.split(':')[0]
    try:
        telnetlib.Telnet(ip, port=str(port), timeout=0.5)
    except:
        return False
    else:
        return True


class ProxyIP:
    """
    从网站上爬取免费的代理IP 和 端口

    表结构：
    | IP | 端口 |

    检测代理是否可用 - https://www.jianshu.com/p/588241a313e7


    """

    def __init__(self, debug_level=3):
        self.httpClient = requests.Session()
        self.debug_level = debug_level

    def httpClient_set_header(self, header):
        pass

    # 从API获取代理地址
    def get_ip_api_89ip(self):
        ips = self.httpClient.get('http://www.89ip.cn/tqdl.html?api=1&num=30&port=&address=&isp=')
        if ips.status_code == 200:
            ips = ips.text.split('\n')[-1].split('<br>')
            ips.pop()
            # ips = [ip for ip in ips if self.detection_ip(ip)]
            ips = self.remove_bad_ip(ips)
            return ips

    # 多线程检测ip
    def remove_bad_ip(self, ips: list):
        """"""
        def _remove_ip(_ip: str):
            if not self.detection_ip(_ip):
                _ips.remove(_ip)

        _ips = ips.copy()
        threads = [threading.Thread(target=_remove_ip, args=(ip,)) for ip in ips]   # 创建线程
        [t.start() for t in threads]        # 激活线程
        [t.join() for t in threads]         # 阻塞主线程 - 守护线程
        # if len(threading.enumerate()) > 1:
        #     time.sleep(0.6)
        return _ips

    # 检测ip的可用性
    def detection_ip(self, ip, port=None):
        _ = detection_ip(ip, port)
        if self.debug_level >= 3:
            if _ is True:
                logger.info(f'{ip}可用')
            else:
                logger.warning(f'{ip}异常！')
        return _


if __name__ == '__main__':
    logger.addHandler(consle_handler)  #
    from time import time as _time

    _start = _time()
    a = ProxyIP()
    _ = a.get_ip_api_89ip()
    print(len(_), _)
    print(_time()-_start)
