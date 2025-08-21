#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : _test.py
@Author     : LeeCQ
@Date-Time  : 2019/12/8 20:53

从 小麦云盘 的分享链接上趴取 下载链接的 全过程；

"""
cookie = 'Cookie: PHPSESSID=7b044a739kcocaqio4mur3dlqc; user_id=1173; login_status=ok; login_key=bd9648d8627f869c08b736563822a536; path_tmp='
import requests, json

host = 'http://xiaomaiyunpan.com:8181'
# url = 'http://xiaomaiyunpan.com:8181/s/y8yzqits?path=%2F'
url = 'http://xiaomaiyunpan.com:8181/s/83wf8sdg'
header_list = header = {
    'Cache-Control': 'max-age=0',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-Hans-CN,zh-Hans;q=0.5',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.102 Safari/537.36 Edge/18.18362',
    'Accept-Encoding': 'gzip, deflate',
    'Host': 'xiaomaiyunpan.com:8181',
    'Connection': 'Keep-Alive',
    'Cookie': 'path_tmp=',
    }

header_list['Origin'] = 'http://xiaomaiyunpan.com:8181'
header_list['Referer'] = url

list_data = '{"action":"list","path":"/"}'

header_list['Content-Length'] = str(len(list_data))

api_urls = {'imgThumb': "/Share/Thumb/",
            'preview': "/Share/Preview/",
            'download': "/Share/Download/",
            'docPreiview': '/Share/DocPreview/',
            'listFile': '/Share/ListFile/'
            }
print(api_urls)
api_list = api_urls['listFile']
api_code = url.split('?')[0].split('/')[-1]
print(api_code)

res = requests.post(host+api_list+api_code, headers=header_list, data=list_data).text  # 下载列表的json
res = json.loads(res)
# print(type(res), res)
# http://xiaomaiyunpan.com:8181/Share/Download/y8yzqits?action=download&path=%2F.gitignore
download_url = host + api_urls['download'] + api_code + '?action=download&path=' + \
               '%2F' + res['result'][0]['name']
header['Referer'] = url
header.pop('Content-Length')
down = requests.get(download_url, headers=header, timeout=3, allow_redirects=False)  # allow_redirect 允许重定向插件
print(down.headers)
print(down)
