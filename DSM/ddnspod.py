#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : ddnspod.py
@Author     : LeeCQ
@Date-Time  : 2020/4/22 16:51
"""
import subprocess
import time
from urllib import request, parse
import json
import logging
import sys

logger = logging.getLogger("FDReader")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
logger.addHandler(consle_handler)

f_old_ip = './old-ip.ini'
f_log = './ip.log'
f_err_log = './ip_err.log'

err = '='*10 + time.strftime( )


class DnspodAPILeecq:
    """leecq.xyz"""
    UA = 'DNS for Python/0.0.2(leecq@leecq.xyz)'

    def __init__(self, format_='json', lang='cn'):
        id_ = ''
        token = ''
        self.api_token = ','.join([id_, token])
        self.format = format_
        self.lang = lang

    def post(self, url: str, data: dict = {}, header: dict = {}) -> dict:
        """使用post方法调用接口"""
        err_code, err_message = 0, ''
        header.update({'User-Agent': self.UA})

        data.update(self.public_arguments())
        data = parse.urlencode(data).encode('utf8')

        req = request.Request(url, data, header)
        res = request.urlopen(req)
        _res = None
        if res.status != 200:
            err_code, err_message = -999, '服务器非200返回！status_code=%s' % res.status
        elif res.readable():
            _res = res.read().decode('utf8')
            try:
                return json.loads(_res)
            except Exception as e:
                logger.warning('不能以JSON字符串解析 > %s' % e)
                err_code = -998
                err_message = '不能以JSON字符串解析 > %s' % e

        return dict({'status': {'code': err_code, 'message': err_message}, 'original_JSON': str(_res)})

    def public_arguments(self) -> dict:
        """请求中的公共参数

        API-DOC: https://www.dnspod.cn/docs/info.html#common-parameters

        login_token 用于鉴权的 API Token
        format {json,xml} 返回的数据格式，可选，默认为xml，建议用json
        lang {en,cn} 返回的错误语言，可选，默认为en，建议用cn
        error_on_empty {yes,no} 没有数据时是否返回错误，可选，默认为yes，建议用no
        user_id 用户的ID，可选，仅代理接口需要， 用户接口不需要提交此参数
        """
        pub = dict()
        pub.setdefault('login_token', self.api_token)
        pub.setdefault('format', self.format)
        pub.setdefault('lang', self.lang)
        return pub

    def api_version(self):
        """获取API版本号"""
        url = 'https://dnsapi.cn/Info.Version'
        return self.post(url, dict())

    def record_update(self, record_id, rr, domain, record_type, value,
                      ttl=600, record_line='默认', record_line_id=None, mx=None, status='enable', weight=None):
        """修改解析记录

        :param domain: 分别对应域名ID和域名, 提交其中一个即可
        :param record_id: 记录ID，必选
        :param rr: 主机记录, 如 www，可选，如果不传，默认为 @
        :param record_type: 记录类型，通过API记录类型获得，大写英文，比如：A，必选
        :param record_line: 记录线路，通过API记录线路获得，中文，比如：默认，必选
        :param record_line_id: 线路的ID，通过API记录线路获得，英文字符串，比如：‘10=1’
                【record_line 和 record_line_id 二者传其一即可，系统优先取 record_line_id】
        :param value: 记录值, 如 IP:200.200.200.200, CNAME: cname.dnspod.com., MX: mail.dnspod.com.，必选
        :param mx: {1-20} MX优先级, 当记录类型是 MX 时有效，范围1-20, mx记录必选
        :param ttl: {1-604800} TTL，范围1-604800，不同等级域名最小值不同，可选
        :param status: [“enable”, “disable”]，记录状态，默认为”enable”，
                如果传入”disable”，解析不会生效，也不会验证负载均衡的限制，可选
        :param weight: 权重信息，0到100的整数，可选。仅企业 VIP 域名可用，0 表示关闭，留空或者不传该参数，表示不设置权重信息
        """
        data = dict(record_id=record_id, sub_domain=rr, domain=domain, record_line=record_line,
                    record_type=record_type, value=value, ttl=ttl, status=status,
                    )
        if record_type == 'MX': data.update(mx=mx or 10)
        if weight is not None: data.update(weight=weight)
        if record_line_id is not None: data.update(record_line_id=record_line_id)
        logger.debug("RECORD_UPDATE - DATE: %s" % data)
        return self.post('https://dnsapi.cn/Record.Modify', data=data)

    def record_remark(self, domain, record_id, remark):
        """更新设置备注

        :param domain, 分别对应域名ID和域名, 提交其中一个即可
        :param record_id 记录ID，必选
        :param remark 域名备注，删除备注请提交空内容，必选
        :return:
        """

        return self.post('https://dnsapi.cn/Record.Remark', dict(domain=domain, record_id=record_id, remark=remark))

    def record_ddns(self, record_id, rr, domain, value, record_line='默认', record_line_id=None):
        """DDNS

        :param domain:, 分别对应域名ID和域名, 提交其中一个即可
        :param record_id: 记录ID，必选
        :param rr: 主机记录，如 www
        :param record_line: 记录线路，通过API记录线路获得，中文，比如：默认，必选
        :param record_line_id: 线路的ID，通过API记录线路获得，英文字符串，比如：‘10=1’ 【record_line 和 record_line_id 二者传其一即可，系统优先取 record_line_id】
        :param value: IP地址，例如：6.6.6.6，可选
        """
        data = dict(sub_domain=rr, record_id=record_id, domain=domain, value=value, record_line=record_line)
        if not record_line_id: data.update(record_line_id=record_line_id)
        return self.post(' https://dnsapi.cn/Record.Ddns', data)


def get_ip():
    """获取本机的IPv6地址，"""
    # interface='eth0'
    interface = 'eth0'
    output = subprocess.getoutput('ifconfig %s' % interface).split('\n')
    # output = """br-lan    Link encap:Ethernet  HWaddr 1C:40:E8:11:16:A8
    #   inet addr:192.168.1.1  Bcast:192.168.1.255  Mask:255.255.255.0
    #   inet6 addr: 2409:8a70:8859:e5a0::1/64 Scope:Global
    #   inet6 addr: fe80::1e40:e8ff:fe11:16a8/64 Scope:Link
    #   UP BROADCAST RUNNING MULTICAST  MTU:1500  Metric:1
    #   RX packets:3714727 errors:0 dropped:0 overruns:0 frame:0
    #   TX packets:5390675 errors:0 dropped:0 overruns:0 carrier:0
    #   collisions:0 txqueuelen:1000
    #   RX bytes:1693368635 (1.5 GiB)  TX bytes:4745220365 (4.4 GiB)""".split('\n')
    # mac = output[0].strip()[-17:]
    ip = [_.strip().split(' ')[2].split('/')[0] for _ in output
          if _.strip().startswith('inet6') and _.strip().endswith('Global')][0]
    return ip


def old_ip():
    """旧的IP地址"""
    try:
        with open(f_old_ip) as f:
            return f.read()
    except Exception:
        return '::'


def write_ip(ip):
    """写新的IP"""
    with open(f_old_ip, 'w') as f:
        return f.write(ip)


def write_log(ip):
    """写日志"""
    with open(f_log, 'a') as f:
        return f.write('\t'.join([time.strftime('%Y-%m-%d %X'), ip]) + '\n')


def update(ip):
    """Update IP."""
    ddns = DnspodAPILeecq()
    record_id = '576687678'  # dsm.leecq.club
    _res = ddns.record_update(record_id=record_id, rr='dsm', domain='leecq.club', record_type='AAAA', value=ip, ttl=120)
    return _res.get('status').get('code') or '-1'


def main():
    """MAIN"""
    _ip = get_ip()
    if old_ip() != _ip:
        if update(_ip) == '1':
            write_ip(_ip)
            write_log(_ip)
            logger.info('IP已经更新！')
        else:
            logger.error('更新IP地址失败. ')
    else:
        logger.info('IP 没有发生变动。')


if __name__ == '__main__':
    main()
