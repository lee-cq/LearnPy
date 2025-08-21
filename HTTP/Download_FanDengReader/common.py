#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : _common
@Author     : LeeCQ
@Date-Time  : 2020/2/29 1:15

2020/3/1 -- 登录优化。

"""
import logging
import sys

logger = logging.getLogger("FDReader")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

import os
import json
from requests import Response

from sqllib import MyMySqlAPI, SQLiteAPI
from HTTP.common import RequestsSession as _Requests

from .err import *

_user, _passwd = '+77075068819', 'e12345'


class FDSQL(MyMySqlAPI):
    """樊登读书的MySQL数据库的封装"""

    def __init__(self, warning=False, dev=True, **kwargs):
        self.SQL_HOST = 't.sql.leecq.xyz'  # 主机
        self.SQL_PORT = 10080  # 端口
        self.SQL_USER = 'FDReader'  # 用户
        self.SQL_PASSWD = 'FDReader123456'  # 密码
        self.SQL_DB = 'FDReader'  # 数据库
        self.SQL_CHARSET = 'gb18030'  # 编码
        if dev:
            self.SQL_USER = 'test'  # 用户
            self.SQL_PASSWD = 'test123456'  # 密码
            self.SQL_DB = 'test'  # 数据库
        super().__init__(host=self.SQL_HOST,
                         port=self.SQL_PORT,
                         user=self.SQL_USER,
                         passwd=self.SQL_PASSWD,
                         db=self.SQL_DB,
                         charset=self.SQL_CHARSET,
                         warning=warning,
                         read_timeout=120,
                         **kwargs
                         )
        self.TABLE_PREFIX = 'FD_'


class Common(_Requests):
    """共有的属性"""
    api_send_code = 'https://api.dushu.io/verificationCode'
    api_login = 'https://api.dushu.io/login'
    api_history = 'https://api.dushu.io/Play/HistoriesV2'

    f_sqlite = './sup/FDBooks.sqlite'
    f_t_sqlite = "./sup/FDT_FD.sqlite"

    def __init__(self, user, passwd, header: dict = None, cookie: dict = None, token: str = None,
                 retry=5, timeout=30, debug_level=3, strict_mode=True,
                 dev=True
                 ):
        super().__init__(timeout, retry)
        self.user, self.passwd = user, passwd
        self.cookies, self.token = cookie, token
        self.debug_level, self.strict_mode = debug_level, strict_mode
        self.wait_time = 1
        self.dev = dev
        # 本地文件准备
        os.makedirs('./sup', exist_ok=True)

        # 模拟客户端会话
        self.client = self.httpClient
        self.set_headers(header)

        # 数据库
        self.mysql = FDSQL(dev=dev)
        if dev:  self.f_sqlite = self.f_t_sqlite
        self.sqlite = SQLiteAPI(self.f_sqlite)
        self.u_sqlite = SQLiteAPI(self.f_sqlite)
        self.table_user = "USER"
        #
        if cookie is not None: self.set_cookies(cookie)
        if user and passwd: self.login(user, passwd)

    def create_table_user(self):
        """创建一个表，用来储存用户账户信息！"""
        _c = (" user VARCHAR,"
              " passwd VARCHAR,"
              " cookies VARCHAR,"
              " token VARCHAR"
              )
        self.u_sqlite.create_table(_c, self.table_user)

    def token_verify(self):
        """验证cookie和token的有效性"""
        _res = self.client_post(self.api_history, json={"pageSize": "10", "maxTime": "", "token": self.token})
        if isinstance(_res, (int, str)): raise HTTPError(f'网络错误 : {_res}')

        _res = _res.json()
        if _res.get('status') == 1:
            return True
        else:
            raise LoginError(_res.get('message'))

    def delete_all_table(self, dev=False):
        """删除当前环境下的全部表 - 包括 - MySQL - SQLite"""
        if self.dev is True or dev is True:
            # MySQL
            _mt, _st = self.mysql.show_table(), self.sqlite.show_tables()
            [self.mysql.write_db(f'DROP TABLE {_}') for _ in _mt
             if _.startswith(self.mysql.TABLE_PREFIX)]
            [self.sqlite.write_db(f'DROP TABLE {_}') for _ in _st
             if _.startswith(self.sqlite.TABLE_PREFIX)]
            logger.warning(f'已经删除全部的以{self.mysql.TABLE_PREFIX}, 开头的数据表')
        else:
            logger.error(f'{self.dev=}, 使用参数 ·dev· 以确保安全')

    def login(self, u, p):
        """登录集成"""
        try:
            if self.token is None or self.cookies is None:
                _l = self.u_sqlite.select(self.table_user, '*', result_type=dict)[0]
                if _l['user'] != u: raise
                self.token = _l['token']
                self.set_cookies(json.loads(_l['cookies']))
            else:
                self.set_cookies(self.cookies)
            self.token_verify()
        except:
            logger.debug(f'免密登录失败 ... ')
            self.login_passwd(u, p)
        logger.info(f'用户 {u} 已经成功登录 ... ')
        # 释放资源
        self.u_sqlite.close_db()
        del self.u_sqlite, self.table_user

    def login_save_token(self, _d: dict) -> bool:
        """保存token"""
        try:
            self.token = _d['token']
            print(f'[+] 登录成功！')
            return True
        except KeyError:
            logger.error(_d.get('message'))
            return False

    def login_passwd(self, u, p):
        """使用账号密码登录樊登读书APP"""
        data = {"password": p, "mobile": u, "source": 1}
        _res = self.client_post(self.api_login, json=data)
        if isinstance(_res, int): raise HTTPError("登录时网络故障或服务器拒绝！")

        _res = _res.json()
        if not self.login_save_token(_res):
            if not self.login_code(u):
                logger.warning('[!] 登陆失败！')
                raise LoginError()

    def login_code(self, u):
        """验证码登录"""
        if self.login_code_send(u):
            _code = input('输入验证码: ')
            _date = f'mobile= &verificationCode={_code}&source=1'
            _res = self.client_post(self.api_login, data=_date)
            if isinstance(_res, int): raise HTTPError('[!] 网络故障或服务器拒绝！')
            _res = _res.json()
            return self.login_save_token(_res)

    def login_code_send(self, u) -> bool:
        """发送验证码"""
        _header = {'Content-Type': 'application/x-www-form-urlencoded'}
        while True:
            _data = f'mobile={u}&source=login'
            _res = self.client_post(self.api_send_code, header=_header, data=_data)
            if isinstance(_res, int): raise HTTPError("[!] 网络故障或服务器拒绝！")
            _res = _res.json()
            if _res.get('status') == 0 and _res.get('success '):
                logger.warning(f'[+] {_res.get("message")}')
                return True
            else:
                logger.warning(f'[-] {_res.get("message")}')
                u = input('手机号可能有问题，重新输入手机号码')

    # def login_passwd(self, u, p):
    #     """使用账号密码登录樊登读书APP"""
    #     if u is None or p is None: raise LoginError('用户名或密码缺失 ... ')
    #
    #     data = {"password": p, "mobile": u, "source": 1}
    #     _res = self.client_post(self.api_login, json=data)
    #     if isinstance(_res, int): raise HTTPError("登录时网络故障或服务器拒绝！")
    #
    #     _res = _res.json()
    #     try:
    #         self.token = _res['token']
    #         self.save_cookie_token()
    #     except KeyError:
    #         logger.error(_res.get('massage'))
    #         raise LoginError(_res.get('massage'))

    def save_cookie_token(self):
        """保存cookie和token"""
        try:
            self.u_sqlite.drop_table(self.table_user)
        except:
            pass
        self.create_table_user()
        self.u_sqlite.insert(self.table_user,
                             user=self.user, passwd=self.passwd,
                             cookies=json.dumps(self.client.cookies.get_dict()),
                             token=self.token
                             )

    @staticmethod
    def dict_2_json(_d: dict):
        """打包为JSON字符串"""
        return {k: json.dumps(v, ensure_ascii=False) if not isinstance(v, (bytes, str)) else v for k, v in _d.items()}

    def header_cookie(self):
        """樊登读书的Headers，"""
        pass

    def get_cookies(self) -> dict:
        """返回客户端的cookie属性"""
        return self.client.cookies.get_dict()

    def set_cookies(self, cookie: dict):
        """更新客户端的cookies"""
        self.client.cookies.update(cookie)

    def set_headers(self, header=None):
        """更新客户端的headers"""
        if header is None:
            header = {"X-DUSHU-APP-VER": "4.0.0",
                      "X-DUSHU-APP-PLT": "1",
                      "X-DUSHU-APP-MUID": "C6C7D37C-6BBE-4EBD-AF0F-F46B10550697",
                      "X-DUSHU-APP-SYSVER": "Version 12.2 (Build 16E227)",
                      "X-DUSHU-APP-DEVID": "324A1831-96E6-437F-BA2A-8D2362AEFA68",
                      "X-DUSHU-APP-DEVTOKEN": "0e2928ab46bec662da25f277f6c12df89ea76b40a946e318a73576209c964ec1",
                      }
        header.setdefault("Accept", "*/*")
        header.setdefault("Accept-Encoding", "br, gzip, deflate")
        header.setdefault("Content-Type", "application/json; charset=utf-8")
        header.setdefault("User-Agent", "bookclub/4.0.0 (iPhone; iOS 12.2; Scale/2.00)")
        header.setdefault("Accept-Language", "en-CN;q=1, zh-Hans-CN;q=0.9")
        header.setdefault("Connection", "keep-alive")
        self.client.headers.update(header)

    def client_post(self, url: str, data='', **kwargs) -> (Response, int):
        """POST 的入口"""
        n = self.retry
        while n:
            n -= 1
            try:
                json_ = self.client.post(url=url, data=data, **kwargs)
                if json_.status_code == 200:
                    if self.debug_level >= 3:
                        logger.debug(f'HTTP请求成功: {url} {data=} {kwargs=}')
                    return json_
                else:
                    if self.debug_level >= 3:
                        logger.warning(f'HTTP请求失败({json_.status_code}): {url}')
            except:
                logger.error(f'HTTP请求错误({sys.exc_info()}):{url}')
                if self.strict_mode:
                    raise HTTPError(f'HTTP请求错误({sys.exc_info()}):{url}')

        logger.error(f'重试{self.retry}次后，依旧请求失败: {url}')
        if self.strict_mode:
            raise HTTPError(f'重试{self.retry}次后，依旧请求失败: {url}')
        return -1

    def get_info(self, url, data_='', **kwargs) -> dict:
        """ 获取JSON信息，并确认是否是正式版。"""
        info = self.client.post(url=url, data=data_, **kwargs)
        if info.status_code == 200:
            _info = info.json()
            if _info['success'] is True:
                if _info.get('trial') is False or _info.get('isBuyed') is True:
                    return _info
                else:
                    logger.warning(f'获取到的是试用版数据检查Cookie；{data_}')
                    if self.strict_mode:
                        raise HTTPError(f'获取到的是试用版数据检查Cookie；{data_}')
            else:
                logger.warning(f'获取书籍详情失败: {_info["message"]}')
                if self.strict_mode:
                    raise HTTPError(f'获取书籍详情失败: {_info["message"]}: {data_}')
        return dict()

    def saveInfo_2TencentSQL(self, local_table, remote_table, compare_key):
        """把数据更新到腾讯MySQL数据库

        :param local_table: 本地表
        :param remote_table: 远程表
        :param compare_key: 比对键
        """
        _l_k = [_[0] for _ in self.sqlite.select(table=local_table, cols=compare_key)]
        _r_k = [_[0] for _ in self.mysql.select(table=remote_table, column_name=compare_key)]
        if len(_l_k) > len(_r_k):
            return self.mysql._insert_rows(
                remote_table, ignore_repeat=True, **self.sqlite.select(local_table, '*', result_type=dict))
        elif len(_l_k) == len(_r_k):
            return 0
        else:
            logger.warning('远程数据大于本地数据')

    def saveInfo_TencentSQL2JSON(self, table_name, json_name: str):
        """把远程数据库的数据下载到本地json文件"""
        with open(json_name, 'w', encoding='utf8') as f:
            f.write(self.mysql.select(table_name, '*', result_type=dict))

    def saveInfo_TencentSQL2SQLite(self, ):
        """把远程数据库的内容下载到本地SQLite数据库"""

    def saveInfo_combine(self):
        """把更新的数据合并到原有的数据中

        1. 合并MySQL  <- - 执行
        2. 合并SQLite
        3. 删除新库。
        """
        # self.saveInfo_2TencentSQL()
        # self.sqlite.insert()


if __name__ == '__main__':
    logger.addHandler(consle_handler)  # 添加控制台
    Common('+77075068819', 'e12345')
