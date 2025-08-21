#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : Mzitu_3.py
@Author     : LeeCQ
@Date-Time  : 2019/12/4 15:32

3.0  从基类重写，
能引用 不继承；
"""
import json
import re
import sys
import logging
import os
import threading
import traceback
import time
import requests
import urllib3
import zipfile
from bs4 import BeautifulSoup

logger = logging.getLogger("Mzitu_3")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(threadName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
logger.addHandler(consle_handler)  #

import warnings
from pymysql import Warning
warnings.filterwarnings('ignore', category=Warning)

from sqllib.MySQL import MyMySqlAPI
from FTP.FTP_client import MyFTP


class MzituSQL(MyMySqlAPI):
    def __init__(self, **kwargs):
        super().__init__(host='t.sql.leecq.xyz',
                         port=10080,
                         user='Mzitu',
                         passwd='Mzitu123456',
                         db='Mzitu',
                         charset='GB18030',
                         **kwargs
                         )


class Mzitu:
    """基类：

    这个类包含了所有的函数，但是不要有控制函数
    """

    def __init__(self, timeout=10, retry=5, debug_level=0,
                 log_root=None, album_root=None
                 ):
        self._timeout = timeout
        self._retry = retry
        self.debug_level = debug_level
        self.log_root = log_root or './sup'
        self.album_root = album_root or './sup/albums'

        os.makedirs(self.log_root, exist_ok=True)
        # os.makedirs(self.album_root, exist_ok=True)

        self._sql = MzituSQL()
        self._sql.set_prefix('M3_')
        self.sheet_albums_list = 'MzituList'
        self.sheet_info = 'Mzitu_info'
        self.sheet_downError = 'DownError'
        self.sql_create_table_DownError()
        self.sql_create_table_albums_list()
        self.sql_create_table_info()

    def sql_create_table_DownError(self):
        cmd = (" SCR_URL     VARCHAR(50)    NOT NULL    UNIQUE, "
               " PAGE_URL    VARCHAR(50)    NOT NULL "
               )
        self._sql.create_table(cmd, table_name=self.sheet_downError)

    def sql_create_table_one_album(self, name):
        command = (" ID         INT             UNSIGNED  AUTO_INCREMENT unique,"  # ID计数 
                   # " IDD        INT                             ,"  # 同易相册的IDD因该相同。
                   " PHOTO_NAME VARCHAR(100)    NOT NULL    unique,"  # 照片的的名字, URL的最后一段
                   " PAGE_UTL   VARCHAR(200)    NOT NULL    ,"
                   " PHOTO_URL  VARCHAR(200)    NOT NULL    ,"  # 照片在Mzitu的绝对URL
                   " LOCAL_PATH VARCHAR(200)                ,"
                   " PHOTO_DATA MEDIUMBLOB                  ,"  # 保存相册内部的数据 - 每张照片的url - 
                   " PRIMARY KEY ( IDD, PHOTO_NAME )"
                   )
        return self._sql.create_table(command, table_name=name)

    def sql_create_table_info(self):
        """"""
        cmd = ("MKey     VARCHAR(20) NOT NULL    UNIQUE, "
               "MValue   VARCHAR(50) "
               )
        return self._sql.create_table(cmd, self.sheet_info)

    def sql_create_table_albums_list(self):
        command = (" ID         INT             UNSIGNED  AUTO_INCREMENT    UNIQUE, "  # ID计数 
                   " IDD        INT             NOT NULL    unique, "  # IDD 相册 标识码
                   " DOWNLOAD   ENUM('N','Y')   NULL DEFAULT 'N', "
                   " ALBUM_NAME VARCHAR(999)    NOT NULL ,  "  # 相册的名字
                   " ALBUM_URL  VARCHAR(999)    NOT NULL , "  # 相册在Mzitu的URL
                   " TIME       DATETIME, "
                   " TAGS       CHAR(10), "
                   " DATA       JSON "  # 保存相册内部的数据 - 每张照片的url - "
                   )
        return self._sql.create_table(command, table_name=self.sheet_albums_list)

    def sql_pooling(self):
        """启用数据库链接池"""
        self._sql.pooling_sql()

    def _write_Error_log(self, model_name):
        file_name = self.log_root + model_name + '.log'
        if self.debug_level <= 2:
            with open(file_name, 'a', encoding='gbk') as log:
                log.write('\n' +
                          f'  {time.strftime("%Y-%m-%d %H:%M:%S")}  '.center(50, '*') +
                          '\n')
            traceback.print_exc(file=file_name)
        if self.debug_level <= 1:
            traceback.print_exc()
        if self.debug_level <= 0:
            pass
        if self.debug_level >= 3:
            raise

    def get_http(self, _url, _headers, timeout=None, except_status_code=200, **kwargs):
        """requests get的统一入口"""
        _timeout = timeout or self._timeout
        _headers.setdefault('Host', _url.split('/')[2])
        _headers.setdefault('User-Agent',
                            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.102 Safari/537.36 Edge/18.18362')

        _n, _s = self._retry, time.time()
        while _n:
            _n -= 1
            try:
                urllib3.disable_warnings()
                response = requests.get(_url, headers=_headers, timeout=_timeout, verify=False, **kwargs)  # get方法
                if response.status_code == except_status_code:  # 查看HTTP状态
                    return time.time() - _s, response
                else:
                    if self.debug_level > 1:
                        logger.warning(f'HTTP({_url})返回异常: {response.status_code}')
            except requests.exceptions.ConnectTimeout:
                logger.error(f'HTTP({_url})返回异常: 连接超时')
            except:
                logger.error(f'HTTP({_url})返回异常: 未知错误')
                self._write_Error_log('HTTPError')
            time.sleep(2)

        logger.error(f'HTTP({_url})重试次数用尽...')
        return -1, 'Error Connect ' + _url

    def save_photo2local(self, dir_name, file_name, data):
        """保存一张图片到本地。

        :return: 0 OR Error
        """
        os.makedirs(self.album_root+'/'+dir_name)
        file_path = '/'.join((self.album_root, dir_name, file_name))
        with open(file_path, 'wb') as f:
            f.write(data)
        return 0

    def save_photo2sql(self, table_name, idd, data):
        """保存一张图片到数据库"""
        return self._sql.update(table_name, 'IDD', idd, PHOTO_DATA=data)

    def download_one_photo(self, _url, referer=None):
        """下载一张照片到内存，并返回数据

        :return 数据字节
        """
        header = {'Referer': referer or 'https://www.mzitu.com/', }
        _, data = self.get_http(_url, header, allow_redirects=False)
        if _ > 0:
            return data.content
        else:
            return -1

    @staticmethod
    def _re_albumsList(text):
        """解析相册列表

        :param text:
        :return:
        """
        idd, url, name = [], [], []
        soup = BeautifulSoup(text, 'lxml')
        for href, _text in [(url.get('href'), url.text) for url in soup.select('p.url > a')][::-1]:
            idd.append(href.split('/')[-1])
            url.append(href)
            name.append(_text)
        idd.reverse()
        url.reverse()
        name.reverse()
        return idd, url, name

    def get_albums_list2sql(self, _url):
        """获取相册列表，并上传到数据库。

        ！倒序上传！
        键值参见：self._create_table_albums_list(self):
        :return int(数据长度), 相册列表
        """
        header = {'Referer': 'https://www.mzitu.com/', }
        _, page = self.get_http(_url, header)
        if _ > 0:
            idds, urls, names = self._re_albumsList(page.text)
            _r = self._sql.insert(self.sheet_albums_list, ignore=True,
                                  IDD=idds, ALBUM_NAME=names, ALBUM_URL=urls)
            return _r, [(i, u, n) for i, u, n in zip(idds, urls, names)]
        else:
            return -1, []

    @staticmethod
    def _re_photoList(text):
        """解析图片列表

        :return
        """
        soup = BeautifulSoup(text, 'lxml')

        title = soup.select('h2.main-title')[0].text  # 获得套图的标题[0]
        tags = soup.select('div.main-meta > span')[0].text.replace('分类：', '').strip()  # 获得分类
        times = soup.select('div.main-meta > span')[1].text.replace('发布于', '').strip()  # 获得发布时间
        page_num = soup.select('div.pagenavi > a')[-2].text  # 获得页码

        album_url = soup.select('div.pagenavi > a')[-2].get('href')
        album_url = album_url[:album_url.rindex('/')]

        pic_pages = [album_url + '/' + str(num) for num in range(1, int(page_num) + 1)]  # 获取图片每个页面的URL，装入列表

        images_model = soup.select('div.main-image > p > a > img')[0].get('src')
        # images = [images_model[:-6] + str(num).rjust(2, '0') + '.jpg' for num in range(1, int(page_num) + 1)]
        # 获取每张图片的URL，装入列表
        data = {'idd': album_url.split('/')[-1],
                'title': re.sub(r'[\\/.:*?"<>| ]', '', title),
                'times': times,
                'tags': tags,
                'pageHost': album_url,
                'pagePhoto': [p.split('/')[-1] for p in pic_pages],
                'imgHost': images_model[:-6],
                'images': [str(num).rjust(2, '0') + '.jpg' for num in range(1, int(page_num) + 1)],
                }
        return data

    def get_photo_list2sql(self, _url):
        """获取相册中的图片列表，并上传到数据库

        键值参见：self._create_table_one_album(self, name):
        +++++ 更新albums_list - data, tags, time 字段  +++++
        :param _url:
        :return: 大于0正常
        :rtype: int
        """
        header = {'Referer': 'https://www.mzitu.com/', }
        _, page = self.get_http(_url, header)
        if _ > 0:
            data = self._re_photoList(page.text)
            return self._sql.update(self.sheet_albums_list, 'IDD', data['idd'],
                                    TIME=data['times'],
                                    TAGS=data['tags'],
                                    DATA=json.dumps(data)
                                    )
        else:
            return -1

    def sql_select(self, table, column_name, *args, result_type=None, **kwargs):
        # print(table, column_name, *args, result_type, kwargs)
        return self._sql.select(table, column_name, *args, result_type=result_type, **kwargs)

    def get_sql(self):
        return self._sql


class MzituRun:
    """包含了Mzitu运行集

    """
    def __init__(self, album_root=None, log_root=None, debug_level=2):
        self.mzitu = Mzitu(debug_level=debug_level,
                           album_root=album_root,
                           log_root=log_root,
                           )
        self.__sql = self.mzitu.get_sql()
        self.sheet_albums_list = self.mzitu.sheet_albums_list
        self.sheet_info = self.mzitu.sheet_info

    def update_albums_list(self):
        self.mzitu.get_albums_list2sql(_url='https://www.mzitu.com/all/')
        self.mzitu.get_albums_list2sql(_url='https://www.mzitu.com/old/')

    def update_albums_data(self):
        # print(self.mzitu.sheet_albums_list)
        url_list = self.mzitu.sql_select(self.mzitu.sheet_albums_list, 'ALBUM_URL', 'ALBUM_NAME', WHERE='DATA is null')
        for url, name in url_list:
            print(f'\r[{time.strftime("%H:%M:%S")}]-正在更新：{name}...', end='')
            self.mzitu.get_photo_list2sql(url)
            time.sleep(0.5)
        return 0

    def save_photo2file(self):
        """保存文件"""
        def save_one(data):
            for url, referer in zip(data['images'], data['pagePhoto']):
                photo = self.mzitu.download_one_photo(data['imgHost'] + url, data['pageHost'] + referer)
                if photo is not -1:
                    self.mzitu.save_photo2local(data['idd'], url, photo)
                else:
                    self.__sql.insert(self.mzitu.sheet_downError, ignore=True,
                                      SCR_URL=data['imgHost'] + url,
                                      PAGE_URL=data['pageHost'] + referer
                                      )
                time.sleep(0.5)
            return 0

        logger.info('START')
        data_list = self.mzitu.sql_select(self.mzitu.sheet_albums_list, 'DATA', WHERE='DOWNLOAD="N"')
        for data_, in data_list:
            data_ = json.loads(data_)
            logger.info(f'DOWNLOAD {data_["title"]}')
            os.makedirs('/'.join((self.mzitu.album_root, data_['idd'])), exist_ok=True)
            if save_one(data_) == 0:
                self.__sql.update(self.mzitu.sheet_albums_list, 'idd', data_['idd'],
                                  DOWNLOAD='Y'
                                  )
        return 0

    def save_photos2FTP(self, cache_dir: str, remote_root):
        """暂不考虑"""
        def __save_photo(dir_, name, photo):
            file = '/'.join((dir_, name))
            with open(file, 'wb') as f:
                f.write(photo)

        def __save_one(data):
            for url, referer in zip(data['images'], data['pagePhoto']):
                photo = self.mzitu.download_one_photo(data['imgHost'] + url, data['pageHost'] + referer)    # 下载文件
                if photo is not -1:
                    __save_photo(data['idd'], url, photo)       # 保存文件
                else:
                    self.__sql.insert(self.mzitu.sheet_downError, ignore=True,      # 错误处理
                                      SCR_URL=data['imgHost'] + url,
                                      PAGE_URL=data['pageHost'] + referer
                                      )
                time.sleep(0.5)
            return 0

        # START
        if not cache_dir.endswith('/'): cache_dir += '/'
        if not remote_root.endswith('/'): remote_root += '/'

        logger.info('START')
        os.chdir(cache_dir)
        data_list = self.mzitu.sql_select(self.mzitu.sheet_albums_list, 'DATA', WHERE='DOWNLOAD="N"')
        for data_, in data_list:
            data_ = json.loads(data_)
            logger.info(f'DOWNLOAD {data_["title"]}')
            os.makedirs(data_['idd'], exist_ok=True)    # 创建文件夹
            if __save_one(data_) == 0:                  # 保存文件夹 -
                self.__sql.update(self.mzitu.sheet_albums_list, 'idd', data_['idd'],
                                  DOWNLOAD='Y'
                                  )


class Mzitu2FTP(Mzitu):

    def __init__(self, cache_root: str, remote_root: str):
        super().__init__()
        if not cache_root.endswith('/'): cache_root += '/'
        self.cache_root = cache_root
        if not remote_root.endswith('/'): remote_root += '/'
        self.remote_root = remote_root

    @staticmethod
    def __save_photo(dir_, name, photo):
        file = '/'.join((dir_, name))
        with open(file, 'wb') as f:
            f.write(photo)

    def __save_one(self, data):
        for url, referer in zip(data['images'], data['pagePhoto']):
            photo = self.download_one_photo(data['imgHost'] + url, data['pageHost'] + referer)  # 下载文件
            if photo is not -1:
                self.__save_photo(data['idd'], url, photo)  # 保存文件
            else:
                self._sql.insert(self.sheet_downError, ignore=True,  # 把下载失败的文件加载到数据库
                                 SCR_URL=data['imgHost'] + url,
                                 PAGE_URL=data['pageHost'] + referer
                                 )
            time.sleep(0.5)
        return 0

    @staticmethod
    def create_ftp(debug=0):
        """"""
        host_ = 'box.u-file.cn'
        user_ = 'leecq/ufile-test'
        passwd_ = 'Fp1ta0JPi9hFgBtNgd6J2wnS0VLL08IP'
        _a = MyFTP(host=host_, user=user_, passwd=passwd_)
        _a.set_debug(debug)
        return _a

    def remove_dir(self, dir):
        logger.info(f'正在删除文件夹 {dir}')
        try:
            os.rmdir(dir)
        except:
            for item in os.listdir(dir):
                new_ = (dir+'/'+item).replace('//', '/')
                if os.path.isdir(new_):
                    self.remove_dir(new_)
                else:
                    os.remove(new_)
        finally:
            os.rmdir(dir)

    # def upload2dir(self, ftp, local, remote):
    #     """"""
    #     for
    #     ftp.upload()

    def upload2FTP(self, data):
        """上传至FTP

        :param data:
        :return:
        """
        logger.info(f'UPLOAD2FTP: {data["title"]}')  #
        idd, name = data['idd'], data['title']
        zip_name = f'{idd}-{name}.zip'
        with zipfile.ZipFile(zip_name, 'w') as fz:
            for f in os.listdir(self.cache_root+idd):
                file_path = (self.cache_root + idd + '/' + f).replace('//', '/').replace(r'\/', '/')
                try:
                    fz.write(file_path)
                except:
                    logger.error(f'{file_path} - {sys.exc_info()}')
        with self.create_ftp() as ftp:
            print('[!]', self.remote_root+idd, self.cache_root+idd)
            try:
                ftp.upload_dir(remote_dir=self.remote_root+idd,
                               local_dir=self.cache_root+idd
                               )
                self._sql.update(self.sheet_albums_list, 'idd', data['idd'],
                                 DOWNLOAD='Y'
                                 )
                ftp.upload(self.remote_root+'_zip/'+zip_name, self.cache_root+zip_name)
            except:
                logger.error(f'File Download Error: {sys.exc_info()}')
        # 清理文件
        self.remove_dir(self.cache_root+idd)
        os.remove(self.cache_root+zip_name)

    def save_photos2FTP(self):
        """"""
        cache_dir = self.cache_root
        # START
        if not cache_dir.endswith('/'): cache_dir += '/'

        logger.info('START')
        os.chdir(cache_dir)
        data_list = self.sql_select(self.sheet_albums_list, 'DATA', WHERE='DOWNLOAD="N"')
        for data_, in data_list:
            data_ = json.loads(data_)
            logger.info(f'DOWNLOAD {data_["title"]}')
            os.makedirs(data_['idd'], exist_ok=True)    # 创建相册文件夹
            if self.__save_one(data_) == 0:             # 下载相册 -
                threading.Thread(target=self.upload2FTP, args=(data_, ), name='UPLOAD_FTP').start()
                # 更新数据库
        return 0


__all__ = ['MzituRun', 'Mzitu', 'MzituSQL', 'Mzitu2FTP']


if __name__ == '__main__':
    a = Mzitu2FTP('/uFile', '/HH/Mzitu')
