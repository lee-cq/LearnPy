#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : woozooo_v1
@Author     : LeeCQ
@Date-Time  : 2020/2/17 18:59

蓝奏云的上传下载链接。

"""
import requests, urllib3, urllib.response
from urllib.parse import urljoin, parse_qsl, urlsplit
from bs4 import BeautifulSoup
from tempfile import gettempdir
from HTTP.common.request_class import RequestsSession as _Requests
import logging
import os
import sys
import re
import json
import time
import inspect

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

__all__ = ['LanDown', 'LanUp']


def header_2_dict(header: str):
    """把header字符串转化为dict"""
    headers, split_char = dict(), ': '
    for line in header.split('\n'):
        header = line.split(split_char)
        header_name = header.pop(0).strip()
        header_value = split_char.join(header).strip()
        if header_name and header_value:
            headers.setdefault(header_name, header_value)
    return headers


def get_function_name():
    """获取正在运行函数(或方法)名称"""
    return inspect.stack()[1][3]


class LanError(Exception): pass


class HTTPError(LanError): pass


class DownError(LanError): pass


class UpError(LanError): pass


class LoginError(UpError): pass



class LanDownV1(_Requests):
    """蓝奏云获取直链 -- v1
        v1：可以获取文件夹的直链
            可以获取文件的直链
        无法获取嵌套文件夹的直链


    判断文件夹或文件：
        查找网页中是否有

    文件：
        1. 请求分享页， 得到 内嵌页链接
            <iframe class="ifr2" name="1581945095" src="< THIS >" frameborder="0" scrolling="no"></iframe>
        2. 请求内嵌页， 得到 json请求页
            type : 'post',
            url : '/ajaxm.php',
            data : { 'action':'downprocess','sign':sg,'ves':1 },
            dataType : 'json',

        3. 请求json页，拼接出 直链 -- 暂时不知道链接是否有超时时间
            https://www.lanzous.com/ajaxm.php  -->


    文件夹：
        1. 请求分享页， 得到

    直链就在分享链接的页面中 -- 但时， 链接时JS拼接的

    尝试创建自己的数据库 以免重复的请求直链 --

    """
    URL_HOST = 'https://www.lanzous.com'

    def __init__(self, share_link: str, retry=3, timeout=30, share_link_only=False):
        """

        :param share_link: 蓝奏云的分享链接
        :param retry:   请求错误的重试次数
        :param timeout: 请求的超时时间
        :param share_link_only: 如果提交了文件夹的分享链接，是否立即获取直链
        """
        super().__init__(timeout=timeout, retry=retry)

        self.share_link, self.share_link_only = share_link, share_link_only

        self._file_links_from_dir = []
        self._original_links = []

        self.run()

    @property
    def get_file_links_from_dir(self):
        """
        如果提交了文件夹的分享链接，将返回一个列表，里面包含了所有文件的分享链接。
        否则返回空的列表。
        """

        return self._file_links_from_dir

    @property
    def get_original_links(self):
        """
        分享链接对应的原始链接 - 直链
        如果 提交的是一个文件夹链接 且 share_link_only = True ,这默认将是一个空的列表。
        否则是一个包含文件名和直链的列表。
        """

        return self._original_links

    def yield_original_link(self):
        """
        这是一个生成器 -
        如果 share_link_only = True : 必须调用此方法
        始终返回一个文件的  文件名 和 直链
        """

        if self.share_link_only:
            for file_name, link in self._file_links_from_dir:
                yield self._file(link)
        else:
            for _ in self._original_links:
                yield _

    def run(self):
        """
        主逻辑 - 已经封装到 __init__ 中
        """
        bs_share_page = self.bs4_get(self.share_link)
        if self._dir(bs_share_page) == -999:
            logger.info(f'提交了文件的分享链接，')
            return self._file_parse(bs_share_page, self.share_link)
        if not self.share_link_only:
            for file_name, link in self._file_links_from_dir:
                self._file(link)
            else:
                logger.warning(f'{self.share_link_only=}')

    def _dir(self, soup: BeautifulSoup):
        """解析一个文件夹分享链接中 包含的文件的分享链接。

        lx=2    &fid=1383484     &uid=1206484                           &pg=1&
        rep=0   &t=1581955718   &k=02c4826f6a47c3cba6aebd5919ffaadf     &up=1
        data : {
        'lx':2,
        'fid':1383484,
        'uid':'1206484',
        'pg':pgs,
        'rep':'0',
        't':ibjkyx,
        'k':ihhx0q,
        'up':1,
                },
        :param soup:
        :return:
        """
        try:
            java_script = soup.text
            if '/filemoreajax.php' not in java_script:
                return -999
            pg = 1
            fid = re.findall(r".*?'fid'.*?:.*?(.*?),", java_script)[0].strip("'")
            uid = re.findall(r".*?'uid'.*?:.*?(.*?),", java_script)[0].strip("'")
            t_name = re.findall(r".*?'t'.*?:.*?(.*?),", java_script)[0].strip("'")
            k_name = re.findall(r".*?'k'.*?:.*?(.*?),", java_script)[0].strip("'")
            t = re.findall(f"var.*?{t_name}.*?=.*?'(.*?)';", java_script)[0].strip("'")
            k = re.findall(f"var.*?{k_name}.*?=.*?'(.*?)';", java_script)[0].strip("'")
            data = f'lx=2&fid={fid}&uid={uid}&pg={pg}&rep=0&t={t}&k={k}&up=1'
            json_ = self.request_post(url=self.URL_HOST + '/filemoreajax.php',
                                      header={'Origin': 'https://www.lanzous.com',
                                              'X-Requested-With': 'XMLHttpRequest',
                                              'Content-Type': 'application/x-www-form-urlencoded'},
                                      data=data
                                      )

            return self._dir_append(json.loads(json_.text))
        except AttributeError:
            logger.error('HTTP错误')
            return -1
        except IndexError:
            logger.error('RE查找错误...')
            return -2

    def _dir_append(self, data: dict):
        if data.get('zt') != 1:
            logger.error(f'服务器返回了错误：{data.get("info")}')
            return 1
        for _file in data.get('text'):
            self._file_links_from_dir.append(
                (_file.get('name_all'), '/'.join([self.URL_HOST, _file.get('id')]))  # 添加元组 (文件名，分享链接)
            )
        return 0

    def _file(self, url) -> tuple or int:
        """

        :param url:
        :return:
        """
        try:
            res_share_page = self.request_get(url)
            return self._file_parse(BeautifulSoup(res_share_page.text, 'lxml'), url)
        except AttributeError:
            return -1

    def _file_parse(self, soup: BeautifulSoup, url):
        """

        :param soup:
        :param url:
        :return:
        """
        iframe = soup.select('iframe')[0].get('src')  # 解析内嵌框架
        file_name = soup.select('div.d > div')[0].text
        json_ = self._file_iframe(self.URL_HOST + iframe, url)
        if isinstance(json_, int):
            logger.error('在获取文件直链的时候出现了HTTP相关错误。')
            return -1
        if json_.get('zt') == 1:
            _original_link = json_.get('dom') + '/file/' + json_.get('url')
            logger.debug('直链获取成功')
            self._original_links.append((file_name, _original_link))  # 追加直链
            return file_name, _original_link
        else:
            logger.error('服务器返回了异常！')
            return 1

    def _file_iframe(self, url, ref_url) -> json or int:
        """

        :param url:
        :param ref_url:
        :return:
        """
        try:
            iframe_page = self.request_get(url, {'Referer': ref_url})  # 请求框架
            sg = re.findall(r"var sg.=.'(.*?)';", iframe_page.text)[0]
            # 请求JSON
            json_page = self.request_get(self.URL_HOST + '/ajaxm.php',
                                         header={'Referer': url,
                                                 'Content-Type': 'application/x-www-form-urlencoded',
                                                 'X-Requested-With': 'XMLHttpRequest',
                                                 'Origin': 'https://www.lanzous.com'},
                                         data=f'action=downprocess&sign={sg}&ves=1')
            return json.loads(json_page.text)
        except AttributeError:
            return -1


class LanDown(LanDownV1): pass


class LanUser(_Requests):
    """蓝奏云上传文件 -- v1

    实现 -
        1. 登录并保持
        2. 批量上传

    """

    URL_HOST = 'https://pc.woozooo.com/'
    URL_ACCOUNT = 'https://pc.woozooo.com/account.php'
    URL_LOGOUT = 'https://pc.woozooo.com/account.php?action=logout&'
    URL_DISK = 'https://pc.woozooo.com/mydisk.php'  # 这是框架
    URL_DISK_ROOT = 'https://pc.woozooo.com/mydisk.php?item=files&action=index'
    URL_MODIFY = 'https://pc.woozooo.com/doupload.php'

    def __init__(self, user, passwd, timeout=30, retry=3):
        super().__init__(timeout=timeout, retry=retry)
        self.user, self.passwd = user, passwd
        # self.httpClient.auth = (user, passwd)
        self.f_cookie = os.path.join(gettempdir(), 'lan.Cookie')
        self.f_folder_info = os.path.join(gettempdir(), 'folder.info')
        #
        self.login(user, passwd)
        # 1 folder_id <int>, folder_node <int>, folder_url <str>, folder_name <str>, path <str>
        self.dir_id_name_list = []
        self.traversal_dir(self.URL_DISK_ROOT)

    def login(self, u, p):
        try:
            logger.debug('准备cookie登录...')
            self.httpClient.cookies.update(self.read_cookie())
            self._login_verify()
            return 0
        except FileNotFoundError:
            logger.warning('没有找到cookies缓存...')
        except LoginError:
            logging.warning('cookies缓存已过期或出错...')

        logger.debug('开始账号密码登录 ... ')
        self.login_user(u, p)

    def _login_verify(self):
        """验证302跳转"""
        if self.httpClient.get(self.URL_DISK, allow_redirects=False).status_code == 302:
            raise LoginError
        else:
            logger.info('从cookies登录成功! 欢迎回来 .. ')

    def login_user(self, u, p):
        """
        POST https://pc.woozooo.com/account.php
        action=login    &task=login     &ref=%2Fmydisk.php  &setSessionId=
        &setToken=      &setSig=        &setScene=          &formhash=5dc76a08  <<----
        &username=           &password=

        :return: 0 or Error
        """
        url = self.URL_ACCOUNT
        header = """
                Origin: https://pc.woozooo.com
                Upgrade-Insecure-Requests: 1
                Content-Type: application/x-www-form-urlencoded
                Sec-Fetch-User: ?1
                Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3
                Sec-Fetch-Site: same-origin
                Sec-Fetch-Mode: navigate
                Referer: https://pc.woozooo.com/account.php?action=login
                Accept-Encoding: gzip, deflate, br
                Accept-Language: zh-CN,zh;q=0.9
                """
        data = ('action=login&task=login&ref=&setSessionId=&setToken='
                f'&setSig=&setScene=&formhash=5dc76a08&username={u}&password={p}')
        _res = self.request_post(url=url, header=header, data=data)
        if isinstance(_res, str): raise HTTPError(f'{get_function_name()}：登录时HTTPError, {_res}')
        if _res.text.find('登录成功，欢迎您回来') != -1:
            logger.info('登录成功，欢迎您回来')
            self.save_cookie()
            return 0
        else:
            info = re.findall(r'<div class="info_b2"><p>(.*?)</p>', _res.text)[0]
            logger.error(f'{info}')
            raise LoginError(info)

    def read_cookie(self) -> dict:
        with open(os.path.join(self.f_cookie), 'r') as f:
            return json.load(f)

    def save_cookie(self):
        _d = self.httpClient.cookies.get_dict()
        with open(self.f_cookie, 'w') as f:
            json.dump(_d, f)

    def logout(self):
        """
        https://pc.woozooo.com/account.php?action=logout&<userName>
        """
        url = self.URL_LOGOUT + self.user
        header = """
            Upgrade-Insecure-Requests: 1
            Sec-Fetch-User: ?1
            Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3
            Sec-Fetch-Site: same-origin
            Sec-Fetch-Mode: navigate
            Referer: https://pc.woozooo.com/mydisk.php
            Accept-Encoding: gzip, deflate, br
            Accept-Language: zh-CN,zh;q=0.9
            """
        try:
            if self.request_get(url, header).status_code == 200:
                logger.info('注销成功')
        except Exception as e:
            logger.error(f'Logout Error: {e}')

    def traversal_dir(self, url: str):
        """遍历子文件夹, GET方法获取页面，从页面提取内容.

        :param url: URL
        :return:
        """
        if not url.upper().startswith('HTTP'): url = urljoin(self.URL_HOST, url)

        header = """Upgrade-Insecure-Requests: 1
                    Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3
                    Sec-Fetch-Site: none
                    Sec-Fetch-Mode: navigate
                    Accept-Encoding: gzip, deflate, br
                    Accept-Language: zh-CN,zh;q=0.9
                    """
        _res = self.request_get(url, header=header)
        if isinstance(_res, str):
            logger.warning(f'文件夹请求失败{url}')
            return -1
        soup = BeautifulSoup(_res.text.replace('&nbsp;', ' '), 'lxml')

        path = soup.select_one('div.f_tp').text
        path = path.replace('\n', '').replace('\t', '').replace(' ', ''). \
            replace('位置:根目录', '').replace('»', '/')
        path = path or ''
        try:
            path = path.replace(re.findall(r'(\(文件：.*?\))', path)[0], '')
        except:
            pass

        for item in soup.select('div#sub_folder_list > div.f_tb'):
            item: BeautifulSoup
            link = urljoin(self.URL_HOST, item.select_one('a').get('href'))  # 绝对路径
            name = item.select_one('a').text.replace(' ', '').replace('\xa0', '')
            _part = dict(parse_qsl(urlsplit(link)[3]))
            _id = _part.get('folder_id')
            _node = _part.get('folder_node')
            self.dir_id_name_list.append({'id': str(_id),
                                          'node': str(_node),
                                          'link': str(link),
                                          'name': str(name),
                                          'path': str('/'.join([path, name]))
                                          })
            # 递归
            self.traversal_dir(link)

    def create_dir(self, name, parent=0, description=''):
        """创建新的文件夹
        POST https://pc.woozooo.com/doupload.php
        task=2&parent_id=0&folder_name=upload-test&folder_description=

        :param name: new folder name
        :param parent: 新文件夹的父目录，新文件夹的挂载点  -  folder_id, folder_name, folder_path
        :param description: 描述
        """
        parent_path = '/'
        for p in self.dir_id_name_list:
            if parent in p.values():
                parent = p['id']
                parent_path = p['path']
                break
        if parent not in [_['id'] for _ in self.dir_id_name_list] + [0, ]:
            logger.error(f'父目录不存在 ! ')
            return -5

        url = self.URL_MODIFY
        header = ""
        data = f'task=2&parent_id={parent}&folder_name={name}&folder_description={description}'
        _res = self.request_post(url, header=header, data=data)
        if isinstance(_res, str):
            logger.error(f"创建文件夹时出现了网络错误：{_res}")
            return -1
        _res = _res.json()
        if _res['zt'] == 1:
            logger.info(f'文件夹{name}创建成功：{"/".join([parent_path, name])}')
            return 0
        else:
            logger.error(f'文件夹{name}创建失败：{_res.get("info")}')
            return 1

    def set_passwd(self, folder, **kwargs):
        """
        """

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            logger.error(f"LanUp退出时错误：\n{exc_type = !s}\n{exc_val = !s}{exc_tb = !s}")


class LanUp(LanUser):
    allow_type = ("doc,docx,zip,rar,apk,ipa,txt,exe,7z,e,z,ct,ke,cetrainer,db,tar,pdf,w3x"
                  "epub,mobi,azw,azw3,osk,osz,xpa,cpk,lua,jar,dmg,ppt,pptx,xls,xlsx,mp3"
                  "ipa,iso,img,gho,ttf,ttc,txf,dwg,bat,imazingapp,dll,crx,xapk,conf"
                  "deb,rp,rpm,rplib,mobileconfig,appimage,lolgezi"
                  ).split(',')
    allow_type_small = 'apk,zip,rar,txt,7z,z,e,ct,doc,docx,exe,ke,tar,db,pdf,w3x'.split(',')
    URL_UPLOAD = 'https://pc.woozooo.com/fileup.php'

    def __init__(self, user, passwd):
        super().__init__(user, passwd)

    def upload(self, file_path: str):
        """
        POST https://pc.woozooo.com/fileup.php
            ------WebKitFormBoundaryW2ra3cXno2dH3yRG
            Content-Disposition: form-data; name="task"

            1
            ------WebKitFormBoundaryW2ra3cXno2dH3yRG
            Content-Disposition: form-data; name="folder_id"     -1
            Content-Disposition: form-data; name="id"               WU_FILE_4
            Content-Disposition: form-data; name="name"            zip.zip
            Content-Disposition: form-data; name="type"            application/x-zip-compressed
            Content-Disposition: form-data; name="lastModifiedDate"     Thu Feb 20 2020 15:32:22 GMT+0800 (中国标准时间)
            Content-Disposition: form-data; name="size"               22

            Content-Disposition: form-data; name="upload_file"; filename="zip.zip"
            Content-Type: application/x-zip-compressed                  <文件内容>

        :return:
        """
        file_size = os.path.getsize(file_path)
        with open(file_path, 'rb') as f:
            file_data = f.read()
        url = self.URL_UPLOAD
        header = """Origin: https://pc.woozooo.com
                    Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryW2ra3cXno2dH3yRG
                    Accept: */*
                    Sec-Fetch-Site: same-origin
                    Sec-Fetch-Mode: cors
                    Referer: https://pc.woozooo.com/mydisk.php?item=files&action=index&u= 
                    Accept-Encoding: gzip, deflate, br
                    Accept-Language: zh-CN,zh;q=0.9
                """
        # folder_id 根目录时-1  ==
        # id ？？
        # type --
        # lastModifiedDate  --
        # size  --
        data = (f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="task"\r\n'
                f'\r\n'
                f'1\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="folder_id"\r\n'
                f'\r\n'
                f'-1\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="id"\r\n'
                f'\r\n'
                f'WU_FILE_4\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="name"\r\n'
                f'\r\n'
                f'zip.zip\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="type"\r\n'
                f'\r\n'
                f'application/x-zip-compressed\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="lastModifiedDate"\r\n'
                f'\r\n'
                f'{time.strftime("%a %b %d %Y %X")} GMT+0800 (中国标准时间)\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="size"\r\n'
                f'\r\n'
                f'{file_size}\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG\r\n'
                f'Content-Disposition: form-data; name="upload_file"; filename="zip.zip"\r\n'
                f'Content-Type: application/x-zip-compressed\r\n'
                f'\r\n'
                f'{file_data}\r\n'
                f'------WebKitFormBoundaryW2ra3cXno2dH3yRG--\r\n'
                )


if __name__ == '__main__':
    logger.addHandler(consle_handler)  # 添加控制台
    file = 'https://www.lanzous.com/i9fp9ib'
    dir_ = 'https://www.lanzous.com/b00z8n2fe'
    self = LanUp('', '')

    print(self.dir_id_name_list)
