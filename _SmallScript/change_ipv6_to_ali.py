#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : change_ipv6_to_ali
@Author     : LeeCQ
@Date-Time  : 2020/2/23 21:34

"""
import os, sys, time

sys.path.append(os.path.abspath('../'))

from cloud_server.ali.ali_dns_domain import AliyunDNS
from IP_port.get_local_ip import get_ipv6
from aliyunsdkcore.acs_exception.exceptions import ServerException


if ipv6 := get_ipv6('WLAN'):
    try:
        print(f'{ipv6 = }')
        r = AliyunDNS().ali_dns_update_record(_record_id='19238411424788480',
                                              _rr='6',
                                              _type='AAAA',
                                              _value=ipv6
                                              )
        print(r)
    except ServerException as e:
        print(e)

else:
    print(f'ipv6地址获取失败，该接口上可能没有获取到公网的ipv6地址! ')

print('3s 秒后关闭 ... ')
time.sleep(3)
