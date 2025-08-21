#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : __init__.py.py
@Author     : LeeCQ
@Date-Time  : 2022/10/2 22:50
"""
import time

import requests
import urllib3
from bs4 import BeautifulSoup
from sqllib import MySqlAPI


class ParseList:
    """"""

    def __init__(self, ):
        self.type = 'text'
        self.fid = 198
        self.session = requests.session()
        urllib3.disable_warnings()
        self.session.headers.update(
            {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/105.0.0.0 Safari/537.36 Edg/105.0.1343.53',
            }
        )
        self.session.verify = False
        self.base_url = 'https://s227v.xyz/pw/'
        self.url = 'thread.php?fid=198&page={page}'
        self.sql = MySqlAPI('a.sql.leecq.cn', port=3306, user='c1024', passwd='WycerGsETHNaEyer', db='c1024', use_unicode=True)

    def parse_list(self, url):
        """目录"""
        headers = {'referer': f'{self.base_url}thread.php?fid=198'}
        res = self.session.get(url, headers=headers)
        if res.status_code != 200:
            return []
        res.encoding = 'utf8'
        b = BeautifulSoup(res.text, 'html')
        trs = b.find_all('tr', {'align': 'center', 'class': 'tr3 t_one'})
        p_list = []
        for item in trs:
            a = item.find('h3').find('a', )
            a: BeautifulSoup
            href = a.get('href')
            text = a.text
            if 'read.php' in href:
                continue
            p_list.append((text, href))
        return p_list

    def list_to_db(self, url):
        """导入数据库"""
        p_l = self.parse_list(url)
        self.sql._write_affair(f'INSERT IGNORE INTO `{self.type}_{self.fid}` (`name`, `url` ) VALUES  (%s ,%s)', p_l)

    def parse_data(self, url):
        """解析数据"""
        headers = {'referer': f'{self.base_url}thread.php?fid=198',
                   'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
                   'sec-ch-ua-platform': 'Windows',
                   'sec-fetch-dest': 'document',
                   'upgrade-insecure-requests': '1'
                   }
        res = self.session.get(url, headers=headers)
        if res.status_code != 200:
            raise FileNotFoundError(f'{res.status_code}')
        res.encoding = 'utf8'
        b = BeautifulSoup(res.text, 'html')
        return b.find('div', {'class': 'f14', 'id': 'read_tpc'}).text.replace('<br>', '\n')

    def main(self):
        """控制器"""
        for _id, url in self.sql.select(f'{self.type}_{self.fid}', 'id', 'url', where='`data` IS NULL'):
            print(_id, self.base_url + url)
            data = self.parse_data(self.base_url + url)
            self.sql.update(f'{self.type}_{self.fid}', 'id', _id, data=data)
            time.sleep(0.8)


if __name__ == '__main__':
    ParseList().main()
