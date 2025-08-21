#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : xiaomai_v1
@Author     : LeeCQ
@Date-Time  : 2020/2/24 22:17

"""
import logging
import os
import sys
import tempfile
import time

logger = logging.getLogger("logger")  # 创建实例
__formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(__formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
# logger.addHandler(consle_handler)  # 添加控制台

import re
import json
import warnings
from selenium.common.exceptions import NoSuchElementException
from urllib.parse import urlencode
#
from HTTP.common.request_class import RequestsSession as _Requests, header_2_dict
from HTTP.common.chromeBrowser import chrome


def similar_deJson(s: str) -> dict:
    """解析一个类似于JSON的字符串。"""

    def del_char(ss: str):
        """批量去除字符，注意先后顺序"""
        return ss.strip().strip('[').strip(']').strip('{').strip('}').strip(',').strip('"').strip("'")

    s, _dic = del_char(s), dict()
    logger.debug(s)
    for i in s.split('\n'):
        i = del_char(i)
        if not i and ':' not in i: continue  # 跳过空行
        k, v = i.split(':')[0], ':'.join(i.split(':')[1:])  # 分列表
        k, v = del_char(k), del_char(v)  # 去除前后的字符
        try:  # 处理数字
            v = int(v)
        except (ValueError, TypeError):
            pass
        v = False if v == 'false' else v
        v = True if v == 'true' else v
        _dic[k] = v
    return _dic


class dict_2_obj(object):
    """把一个字典转化为可访问的数据结构。 """

    def __init__(self, d):
        for a, b in d.items():
            if isinstance(b, (list, tuple)):
                setattr(self, a, [dict_2_obj(x) if isinstance(x, dict) else x for x in b])
            else:
                setattr(self, a, dict_2_obj(b) if isinstance(b, dict) else b)


class HTTPError(Exception):
    """HTTPError"""


class TooMatchRequestsWarning(Warning):
    """可能产生大量的HTTP请求"""


class XiaoMaiError(Exception):
    """主错误"""


class LoginError(XiaoMaiError):
    """登录错误"""


class XiaoMaiApi:
    """API链接"""
    host = 'http://v.own-cloud.cn'
    share_down = 'http://v.own-cloud.cn/Share/Download/'
    # ./Share/Download/<ShareId>?action=download&path=<FilePath> 文件夹下的文件 访问这个链接会出现302跳转
    share_list_file = 'http://v.own-cloud.cn/Share/ListFile/'  # ShareId
    user_home = 'http://v.own-cloud.cn/Home'  #


class Share(_Requests):
    """小麦云盘分享链接直链获取  -  2020/02/25 已经实现所有的功能  但是原始链接也需要Referer字段
                                            尝试使用js修改请求字段

    http://v.own-cloud.cn/s/y8yzqits 文件夹测试
    http://v.own-cloud.cn/s/83wf8sdg 文件测试

    实现功能 -
        1. 获取文件的下载链接
        2. 获取文件的原始链接

        接口函数：
            yield_original_links(self) -> list - (name, path, link)

    1. 文件 --
        1 打开文件链接 - 设置Cookie
        2 点击下载按钮 - 请求下载API
        3 返回Location 重定向链接

    2. 文件夹
        1 打开分享链接 - 设置cookie
        2 列出文件列表 -> json
        3 下载 - GET ./Share/Download/<ShareId>?action=download&path=<FilePath>

    """

    def __init__(self, share_link: str, /, timeout=30, retry=3):
        """

        :param share_link:
        :param timeout:
        :param retry:
        """
        super().__init__(timeout=timeout, retry=retry)
        self.share_link = share_link
        self.share_id = share_link.split('/')[-1]
        self.set_headers('Referer: http://v.own-cloud.cn/')

        # Run
        self.share_page = self.request_get(share_link)

        # 从页面得到api接口的访问URL -> [download, listFile, preview, imgThumb, docPreiview,]
        self.api_url = similar_deJson(re.compile(r'apiURL.?=(.*?);', re.S).findall(self.share_page.text)[0])
        self.share_info = similar_deJson(re.compile(r'shareInfo.?=(.*?);', re.S).findall(self.share_page.text)[0])
        self.main_title = similar_deJson(re.compile(r'siteInfo.?=(.*?);', re.S).
                                         findall(self.share_page.text)[0])['mainTitle']

        self.file_list = self.list_share_folder()  # 列出文件列表
        self.down_links = self.list_down_links  # [(name, path, link)]

    def run(self):
        """主程序逻辑 - __init__

            获得 share页面
                获取页面中的API链接 -
                获取页面的分享链接 -
                获取页面的主标题 -

            得到文件列表 -  - 分享链接是文件的话，文件列表是空白的
            拼接下载链接 -  - 分享链接是文件夹的话，下载链接中包含查询字符串

            批量去除

        """

    # def _apiURL(self):
    #     """从Javascript中获取apiURL="""
    #     return similar_deJson(re.compile(r'apiURL =(.*?);',re.S).findall( self.share_page.text)[0])
    #
    # def _fileName(self):
    #     """从Js中提取文件名"""
    #     return similar_deJson(re.compile(r'shareInfo=(.*?);', re.S).findall(self.share_page.text)[0])

    def list_original_links(self):
        """列出所有的原始链接"""
        warnings.warn('使用这个函数可能产生大量的HTTP请求，可能会遭到服务器的拒绝！\n'
                      '如果不是非常的需要，应该慎重的考虑使用这个方法！\n'
                      '更好的替代方案是使用属性：yield_original_links, 在你需要的时候生成原始链接\n'
                      '3s后继续！', TooMatchRequestsWarning)
        time.sleep(3)
        return [i for i in self.yield_original_links()]

    def yield_original_links(self):
        """生成器：生成原始下载链接"""
        logger.warning('原始链接需要添加Referer头 -> ')
        if self.is_folder:
            for i in self.list_down_links:
                i = list(i)  # 元组转换
                _r = self.httpClient.head(i[2])

                i[3], i[2] = i[2], _r.headers['Location']
                yield i
        else:
            logger.warning(f'分享链接是文件，此方法不可用')
            return []

    @property
    def list_down_links(self) -> list:
        """列出所有的下载链接"""
        logger.debug(self.file_list)
        if self.is_file:
            return [self.main_title, '/', XiaoMaiApi.host + self.api_url['download'], ]
        else:
            return [(item["name"], item["path"],
                     XiaoMaiApi.host + self.api_url['download'] +
                     '?{}'.format(
                         urlencode(
                             {'action': 'download',
                              'path': "/".join([item["path"], item["name"]]).replace('//', '/')}))
                     )
                    for item in self.file_list
                    ]

    @property
    def is_folder(self) -> bool:
        """The Share link is a folder? -> True or False"""
        # ======================================
        #  此方法需要一个额外的请求
        # ======================================
        # if len(self.file_list): return True
        # else: return False
        # ======================================
        return not self.is_file

    @property
    def is_file(self) -> bool:
        """The Share link is a file? -> True or False"""
        if self.share_page.text.find('fileShare') != -1:
            return True
        else:
            return False

    def list_share_folder(self, path='/'):
        """列出文件列表 - 如果分享链接是一个文件的话，返回空

        POST http://v.own-cloud.cn/s/yet4gfh1  <- {action: list, path: path}
        """
        _files, path = [], '{"action":"list","path":"%s"}' % path
        logger.debug(f'{path = }')
        _res = self.request_post(XiaoMaiApi.share_list_file + self.share_id, data=path)
        if isinstance(_res, str): raise HTTPError('列出文件异常...')
        _res = _res.json()['result']
        _files += [_i for _i in _res if _i['type'] == 'file']
        logger.debug(_res)
        [_files.extend(self.list_share_folder('/'.join([_i['path'], _i["name"]]).replace('//', '/')))
         for _i in _res if _i['type'] == 'dir']
        return _files

    def down_share_file(self):
        pass

    def down_share_folder(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        logger.warning(f'{exc_type = }\n{exc_val = }\n{exc_tb = }')


class User(_Requests):
    """登录后的相关操作

    实现功能：
        1. 在指定位置创建文件夹
        2. 删除指定的文件或文件夹
    """

    def __init__(self, timeout=30, retry=3, cookies_path: str = ''):
        super().__init__(timeout, retry)

        if cookies_path == '':
            cookies_path = os.path.join(tempfile.gettempdir(), 'xiaoMai.cookies')
        self.f_cookies = cookies_path
        if not os.path.isfile(cookies_path):
            os.makedirs(self.f_cookies, exist_ok=True)
            self.f_cookies = os.path.join(self.f_cookies, 'xiaoMai.cookies')

        self.current_page = ''
        self.current_path = '/'
        self.current_files = []

    def login(self, _u='', _p=''):
        """账号密码登录存在验证码的问题"""
        try:
            with open(self.f_cookies) as f:
                cookies = json.load(f)
            return self.login_with_cookie(**cookies)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f'cookie登录异常！ {e}')
            return self.login_web(_u, _p)

    def login_web(self, _u: str = '', _p: str = ''):
        """从web页面登录"""
        c = chrome()
        c.get(XiaoMaiApi.user_home)
        try:
            c.find_element_by_name('email').send_keys(_u)
            c.find_element_by_name('password').send_keys(_p)
            c.find_element_by_name('captcha').send_keys('')
        except NoSuchElementException:
            logger.warning(f'没有找到元素...')
        while True:
            time.sleep(0.2)
            if not c.current_url.startswith(XiaoMaiApi.user_home):
                print('等待用户输入 ... ', end='\r')
            else:
                cookies = {item['name']: item['value'] for item in c.get_cookies()}
                c.quit()
                return self.login_with_cookie(**cookies)
                # return cookies

    def login_with_cookie(self, s: str = None, /, **kwargs):
        """从Cookies登陆

        cookies 中应该包含的键 -> PHPSESSID, user_id, login_key, login_status 四个 <-
        cookies 的获取方法，网页登录成功后
        """
        if s is not None:
            s = {k: v for k, v in [item.split('=', maxsplit=2) for item in s.split('; ')]}
            kwargs.update(s)
        self.set_cookies(kwargs)
        return self._login_verify()

    def _login_verify(self):
        """验证登录

        判断依据：   如果登录失败会302至login
        """
        _r = self.httpClient.get(XiaoMaiApi.user_home, allow_redirects=False)
        if _r.status_code == 200:
            logger.info(f'登录成功！')
            self.current_page = _r.text
            self.current_path = '/'
            self.current_files = []
            self._save_cookies()
            return True
        else:
            logger.error('登录失败！检查cookies的有效性！')
            raise LoginError('登录失败！检查cookies的有效性！')

    def _save_cookies(self):
        """保存cookies到本地"""
        with open(self.f_cookies, 'w') as f:
            cookies = self.httpClient.cookies.get_dict()
            logger.debug(f'{type(cookies)}: {cookies}')
            return json.dump(dict(cookies), f)

    def chdir(self, path):
        """跳转到指定文件夹 - 等同于更改工作目录

        :param path: 目录名
        :return:
        """

    def create_dir(self, name, parents):
        """在指定的位置创建一个文件夹。

        :param name:
        :param parents:
        :return:
        """
        

    def delete_item(self, name: (str, list, tuple), *args, **kwargs):
        """删除指定元素 - 可以是文件夹 也可以是 文件 多文件

        :param name:
        :param args:
        :param kwargs:
        :return:
        """

    def upload_file(self, path):
        """上传文件

        :param path:
        :return:
        """

    def move_item(self, old_path, new_path):
        """移动文件或文件夹

        :param old_path:
        :param new_path:
        :return:
        """

    def rename(self):
        """重命名文件

        :return:
        """

    def share_item(self):
        """分享文件或文件夹"""

    def user_down_link(self):
        """获取文件的下载链接"""

    def user_original_link(self):
        """获取文件的原始链接"""

    def down_user_file(self):
        pass


if __name__ == '__main__':
    logger.addHandler(consle_handler)  # 添加控制台

    self = Share('http://v.own-cloud.cn/s/yet4gfh1')
    print(self.list_down_links)

    # =+++++++++++++++++++++++++++++++++++=
    # self = User()
    # # self.login_with_cookie('PHPSESSID=pnmc3v58bgbf2kp3gnjh12fq47; user_id=1173; login_status=ok; login_key=bd9648d8627f869c08b736563822a536')
    # c = self.login('@qq.com', '')
    # print(c)
