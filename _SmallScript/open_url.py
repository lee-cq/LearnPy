# coding:utf8
import os
import requests

i = 1
for url in open('./_sup/urlList.txt', 'r', encoding='gbk').read().split('\n'):
    print(url[:4])
    if url[:4] == 'http':
        os.system(f'"start" {url}')
        print(url)
    if i % 30 == 0: input('.暂停.')
    i += 1
