#!/bin/env python
"""

创建表：
table_name: product_id
title, resource_id, download_url, md5, is_downloaded
标题   资源ID        下载地址         是否下载


"""

import json
import os
import time
from pathlib import Path

import requests

from sqllib import SQLiteAPI

import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级


def path_replace(_s):
    """路径字符替换"""
    for _ in r'/\&^" |:*?<>•,\'':
        _s = _s.replace(_, '_')
    logger.debug(f'非法字符替换-> {_s}')
    return _s


class TokenInvalid(ValueError):
    """Token无效"""


class ProductInfoNotFound(Exception):
    """课程信息没有更新"""


class ResourceNotFound(Exception):
    """资源Json没有找到"""


class TableIndex:
    """索引表字段"""
    product_id = 'product_id'
    product_name = 'product_name '
    anchor = 'anchor'
    product_img_url = 'product_img_url'
    resource_count = 'resource_count'
    resource_length = 'resource_length'
    resource_json = 'resource_json'


class TableResource:
    """资源表字段"""
    title = 'title'
    resource_id = 'resource_id'
    download_url = 'download_url'
    md5 = 'md5'
    is_downloaded = 'is_downloaded'


class DownloadHuaZhangVideo:
    """下载华章书院的视频课程"""
    table_index_name = '_index'

    def __init__(self, product_id, token, workdir, downloader='self'):
        self.downloader = downloader
        self.workdir = Path(workdir)
        self.product_id = product_id
        self.token = token

        self.workdir.mkdir(parents=True, exist_ok=True)
        self.sql = SQLiteAPI(self.workdir / 'HuaZhang.sqlite')
        self.create_table_index()

    def create_table_index(self):
        """创建索引库"""
        _create_sql = (f"{TableIndex.product_id} VARCHAR UNIQUE, "  # 
                       f"{TableIndex.product_name} VARCHAR, "  # 课程名字
                       f"{TableIndex.anchor} VARCHAR,  "  # 作者
                       f"{TableIndex.product_img_url} VARCHAR, "  # 课程图片URL
                       f"{TableIndex.resource_count} INT, "  # 课程资源数
                       f"{TableIndex.resource_length} VARCHAR, "  # 课程资源时长
                       f"{TableIndex.resource_json} TEXT"  # 资源原始JSON
                       )
        return self.sql.create_table(_create_sql, self.table_index_name, exists_ok=True)

    def create_table_resource(self):
        """创建一张数据表"""
        _create_sql = (f"{TableResource.title} VARCHAR(256), "
                       f"{TableResource.resource_id} VARCHAR(64) UNIQUE , "
                       f"{TableResource.download_url} VARCHAR, "
                       f"{TableResource.md5} VARCHAR, "
                       f"{TableResource.is_downloaded} INT default 0"  # 0 没下载 1 已下载
                       )
        self.sql.create_table(_create_sql, table_name=self.product_id, exists_ok=True)

    def get_product_info(self):
        """获取课程信息
        
        POST https://www.hzmedia.com.cn/api/column_detail_get.ashx HTTP/1.1
        Host: www.hzmedia.com.cn
        Connection: keep-alive
        Content-Length: 68
        Origin: http://yd.hzmedia.com.cn
        User-Agent: Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)
        Content-Type: application/x-www-form-urlencoded
        Accept: */*
        Sec-Fetch-Site: cross-site
        Sec-Fetch-Mode: cors
        Sec-Fetch-Dest: empty
        Referer: http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id=p_5f6b0997e4b01b26d1bbddfc
        Accept-Encoding: gzip, deflate, br
        Accept-Language: zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7
        
        id=p_5f6b0997e4b01b26d1bbddfc&token=xxx
        """
        _headers = {
            "Origin": "http://yd.hzmedia.com.cn",
            "User-Agent": "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)",
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "*/*",
            "Sec-Fetch-Site": "cross-site",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": f"http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id={self.product_id}",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7",
        }
        _body = f'id={self.product_id}&token={self.token}'
        _res = requests.post('https://www.hzmedia.com.cn/api/column_detail_get.ashx', headers=_headers, data=_body)
        try:
            logger.debug(_res.json())
            if _res.json()['code'] == 4003:
                raise TokenInvalid()
            data = _res.json()['data']
            self.sql.insert(self.table_index_name, ignore_repeat=True,
                            product_id=self.product_id,
                            product_name=path_replace(data['title']),
                            anchor=data['anchor'],
                            product_img_url=data['img_url_bak'],
                            resource_count=int(data['resource_count']),
                            resource_length=data['resource_length']
                            )
            logger.info(f"写数据库`{self.table_index_name}`成功, {self.product_id} -> {data['summary']}")
        except (KeyError, TypeError):
            logger.error(f"获取课程相信信息失败: {_res.json()['msg']}")
            return _res.json()['msg']

    def get_resource_list_json(self):
        """获取视频资源列表
        POST https://www.hzmedia.com.cn/api/resource_list_get.ashx HTTP/1.1
        Host: www.hzmedia.com.cn
        Connection: keep-alive
        Content-Length: 154
        Origin: http://yd.hzmedia.com.cn
        User-Agent: Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)
        Content-Type: application/x-www-form-urlencoded
        Accept: */*
        Sec-Fetch-Site: cross-site
        Sec-Fetch-Mode: cors
        Sec-Fetch-Dest: empty
        Referer: http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id=p_5f6b0997e4b01b26d1bbddfc
        Accept-Encoding: gzip, deflate, br
        Accept-Language: zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7
        
        product_id=p_5f6b0997e4b01b26d1bbddfc&page_index=2&page_size=10&order_by=created_at%3Aasc&resource_type=0&is_try=-1&token=9b027f2181691d8dcb21d039b5f557df
        """
        try:
            page_size = self.sql.select(self.table_index_name, TableIndex.resource_count,
                                        where=f'{TableIndex.product_id}="{self.product_id}"')[0][0]
            _ = page_size > 5
        except (IndexError, TypeError):
            raise ProductInfoNotFound()
        _headers = {'Origin': 'http://yd.hzmedia.com.cn',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)',
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'Accept': '*/*',
                    'Sec-Fetch-Site': 'cross-site',
                    'Sec-Fetch-Mode': 'cors',
                    'Sec-Fetch-Dest': 'empty',
                    'Referer': 'http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id=p_5f6b0997e4b01b26d1bbddfc',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
                    }
        _body = (f'product_id={self.product_id}'
                 f'&page_index=1&page_size={page_size + 1}'
                 f'&order_by=created_at%3Aasc'
                 f'&resource_type=0'
                 f'&is_try=-1'
                 f'&token={self.token}')
        _res = requests.post('https://www.hzmedia.com.cn/api/resource_list_get.ashx', headers=_headers, data=_body)
        _res_j = _res.json()
        if _res.json()['code'] == 4003:
            raise TokenInvalid()
        if _res_j['code'] != 0:
            logger.warning(f"获取课程JSON时遇到错误: _res_j['msg']")
            return _res_j['msg']
        self.sql.update(self.table_index_name, TableIndex.product_id, self.product_id, resource_json=_res.text)
        logger.info(f'课程`{self.product_id}`的课程列表Json更新成功 ！')

    def update_table_resource(self):
        """更新资源表"""
        try:
            _res_j = json.loads(self.sql.select(self.table_index_name, TableIndex.resource_json,
                                                where=f'{TableIndex.product_id}="{self.product_id}"')[0][0])
        except (IndexError, TypeError):
            raise ResourceNotFound()
        title, re_id = zip(*[(_['title'], _['resource_id']) for _ in _res_j['data']['list']])
        self.create_table_resource()
        self.sql.insert(self.product_id, title=title, resource_id=re_id, ignore_repeat=True)

    def _get_video_url(self, _resource_id):
        """取得资源原始URL
        POST https://www.hzmedia.com.cn/api/resource_detail_get.ashx HTTP/1.1
        Host: www.hzmedia.com.cn
        Connection: keep-alive
        Content-Length: 115
        Origin: http://yd.hzmedia.com.cn
        User-Agent:
        Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)
        Content-Type: application/x-www-form-urlencoded
        Accept: */*
        Sec-Fetch-Site: cross-site
        Sec-Fetch-Mode: cors
        Sec-Fetch-Dest: empty
        Referer: http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id=p_5f50a72de4b0158ded4e21da
        Accept-Encoding: gzip, deflate, br
        Accept-Language: zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7

        product_id=p_5f50a72de4b0158ded4e21da&resource_id=v_5f50aaefe4b0158ded4e23af&token=9b027f2181691d8dcb21d039b5f557df
        """
        _header = {
            "Origin": "http://yd.hzmedia.com.cn",
            "User-Agent": "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)",
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "*/*",
            "Sec-Fetch-Site": "cross-site",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": f"http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id={self.product_id}",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7",
        }
        _body = f'product_id={self.product_id}&resource_id={_resource_id}&token={self.token}'
        _res = requests.post('https://www.hzmedia.com.cn/api/resource_detail_get.ashx',
                             headers=_header,
                             data=_body,
                             # verify=False,
                             ).json()
        if _res['code'] == 4003:
            raise TokenInvalid()
        _resource_url = _res['data'].get('video_url') or _res['data'].get('audio_url')
        if _resource_url is not None:
            self.sql.update(self.product_id, TableResource.resource_id, _resource_id,
                            download_url=_resource_url)
            return _resource_url
        else:
            raise ResourceNotFound()

    def download_video(self, _url, file_name, save_path, chunk_size=20480):
        """下载视频文件"""

        def spend(now, total, s_t):
            """速度回显"""
            now, total = int(now), int(total)
            print(f'\r正在下载：{save_path}/{file_name}: {now / 1024 ** 2:.2f} Mb / {total / 1024 ** 2:.2f} Mb'
                  f'({(int(now) / int(total)) * 100:.2f} % ) '
                  f'({(now / 1024) / (time_1 - time_2):.2f} Kb/s )...',
                  end='        ')

        _headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/81.0.4044.138 Safari/537.36 NetType/WIFI MicroMessenger/7.0.20.1781(0x6700143B) WindowsWechat(0x6304051b)",
            "Referer": "http://yd.hzmedia.com.cn/pages/curriculum/curriculumDetails?id=p_5f50a72de4b0158ded4e21da",
            "Accept-Language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7",
        }
        _stream = requests.get(_url, headers=_headers)
        _total = _stream.headers['Content-Length']
        with open(self.workdir / save_path / file_name, 'wb') as _f:
            _now_size, _s_t = 0, time.time()
            for _ in _stream.iter_content(chunk_size=chunk_size):
                time_1 = time.time()
                _now_size += _f.write(_)
                spend(_now_size, _total, _s_t)
                time_2 = time_1
        return 0

    def _run_get_video_url(self):
        for _re_id, _url in self.sql.select(self.product_id, TableResource.resource_id, TableResource.download_url):
            if _url is None:
                self._get_video_url(_re_id)
                time.sleep(1.5)

    def _run_download_video(self):
        _p = self.sql.select(self.table_index_name, TableIndex.product_name,
                             where=f'{TableIndex.product_id}="{self.product_id}"')[0][0]
        self.workdir.joinpath(path_replace(_p)).mkdir(exist_ok=True, parents=True)
        video_list = self.sql.select(self.product_id,
                                     TableResource.title,
                                     TableResource.resource_id,
                                     TableResource.download_url,
                                     TableResource.md5,
                                     TableResource.is_downloaded)
        _f = open('tmp.cmd', 'wb')
        for _title, re_id, _url, md5, _is_down in video_list:
            _extent_name = _url.split('.')[-1]
            if _is_down == 0:
                _res = -1
                if self.downloader == 'self':
                    _res = self.download_video(_url, save_path=_p, file_name=_title + '.mp4')

                elif self.downloader == 'idm':
                    _c = (r' "idman.exe" '
                          f' /d {_url} /p "{self.workdir / _p}" /f "{path_replace(_title)}.{_extent_name}" /a ')
                    logger.debug(f' IDM下载命令 {_c}')
                    _res = os.popen(_c)
                    _res.read()
                    _res = _res.close()
                    _res = 0 if _res is None else _res

                    logger.debug(f'调用IDM执行结果: {_res}')
                    # _f.write((_c + '\n').encode('gbk', errors='replace'))
                if _res == 0:
                    self.sql.update(self.product_id, TableResource.resource_id, re_id, is_downloaded=1)
        _f.close()

    def _run_get_resource_list_json(self):
        try:
            self.get_resource_list_json()
        except ProductInfoNotFound:
            self.get_product_info()

    def _runner(self):
        """启动器        """
        while True:
            try:
                self.update_table_resource()
                self._run_get_video_url()
                self._run_download_video()
                return 0
            except ProductInfoNotFound:
                self.get_product_info()
            except ResourceNotFound:
                self._run_get_resource_list_json()
            except TokenInvalid:
                return 3


def main():
    """列表启动
    'p_5f0d65d7e4b04349896ba1c5', 'p_5d79d7bb431f2_ZY3R95fQ', 'p_60769e96e4b09890f0e36ea6', 'p_60a32a38e4b01e969a61eb42',
          'p_5bab4ae73b56b_0RB7yUbc', 'p_60c9ab7ae4b0f120ffc7a126', 'p_5d5f48a084d7f_wsJUMllP', 'p_5bd171323f1ab_WZCsSVIW',
          'p_5d36b2a66ce9f_j3MvGcFQ', 'p_607542c9e4b071a81eb177b5', 'p_5d70cfd4624aa_eYNfy2bY', 'p_5ff2afc7e4b0da36c09781ca',
          'p_5a0d66929f9a5_MHuC8N2J', 'p_60c9c636e4b0c726421fba89', 'p_5a4de2f79e6cc_Mkc3F0lF', 'p_5aab26768d09c_skfe5JKb',
          'p_5d102d5f74f1d_i4wd5s03', 'p_5eb61f9713fe2_TaSlGt6X', 'p_5a2f43279dbe9_s14QL0f2', 'p_5c91fdc9005f7_J3CITGvF',
          'p_5f598249e4b027e9077b27d9',
    """
    _s = ['p_5a4de2f79e6cc_Mkc3F0lF', 'p_5aab26768d09c_skfe5JKb', 'p_5d102d5f74f1d_i4wd5s03', 'p_5eb61f9713fe2_TaSlGt6X',
          'p_5a2f43279dbe9_s14QL0f2', 'p_5c91fdc9005f7_J3CITGvF', 'p_5f598249e4b027e9077b27d9',
          ]
    for _ in _s:
        logger.info(f'++++ 开始 {_} ==== ')
        a = DownloadHuaZhangVideo(product_id=_, token='9b027f2181691d8dcb21d039b5f557df', downloader='idm',
                                  workdir=r'E:\OneDrive - licq\文档 - shareDrive\章华')
        a._runner()

        # os.system('cmd /c tmp.cmd')


if __name__ == '__main__':
    logger.addHandler(console_handler)
    main()

    # a = DownloadHuaZhangVideo(product_id='p_5d79d7bb431f2_ZY3R95fQ',
    #                           token='9b027f2181691d8dcb21d039b5f557df',
    #                           downloader='idm')
    # a._runner()
