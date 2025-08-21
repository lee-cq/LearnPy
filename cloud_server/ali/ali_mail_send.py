#!/usr/bin/env python
#coding=utf-8

from aliyunsdkcore.client import AcsClient
from aliyunsdkcore.request import CommonRequest
client = AcsClient('<accessKeyId>', '<accessSecret>', 'cn-hangzhou')

def send_single():
    """https://help.aliyun.com/document_detail/29444.html?spm=a2c4g.11186623.6.598.73df4098JUb11B"""
    request = CommonRequest()
    request.set_accept_format('json')
    request.set_domain('dm.aliyuncs.com')
    request.set_method('POST')
    request.set_protocol_type('https') # https | http
    request.set_version('2015-11-23')
    request.set_action_name('SingleSendMail')

    request.add_query_param('RegionId', "cn-hangzhou")
    request.add_query_param('AccountName', "api@m.leecq.xyz")
    request.add_query_param('AddressType', "0")
    request.add_query_param('ReplyToAddress', "false")
    request.add_query_param('ToAddress', "lee-cq@qq.com")
    request.add_query_param('Subject', "测试")
    request.add_query_param('TextBody', "TXT测试")
    request.add_query_param('FromAlias', "PPP")

    response = client.do_action(request)
    # python2:  print(response) 
    print(str(response, encoding = 'utf-8'))
    
def send_