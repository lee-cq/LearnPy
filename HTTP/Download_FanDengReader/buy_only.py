#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : buy_only
@Author     : LeeCQ
@Date-Time  : 2020/2/29 21:44

* v.1.1
    1. 修改细节，
    2. 增加 --all 参数

* v.1.2
    更新程序 - headers

* v.1.3
    增加验证码登录方法！

"""

import logging
import sys, os.path
import time

sys.path.append(os.path.split(__file__)[0])
_user_marking = 'Self v.1.2 2020/3/13 (Change App Version)'
headers = """User-Agent: KKWeight_Android
X-DUSHU-APP-PLT: 2
X-DUSHU-APP-SYSVER: 5.1.1
X-DUSHU-BUILD-IDENTIFIER: com.kebida.dushu
X-DUSHU-APP-DEVTOKEN: xxx
X-DUSHU-APP-VER: 4.0.6
X-DUSHU-APP-CHN: yingyongbao
X-DUSHU-APP-MUID: 865166029554683
X-DUSHU-APP-DEVID: 865166029554683
X-DUSHU-APP-ANDROID: 8743e5d01e33ba6c
"""

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

from urllib3 import disable_warnings
from requests import Session, Response
from pymysql import connect
from time import sleep


def header_2_dict(header: str) -> dict:
    """把header字符串转化为dict"""
    headers, split_char = dict(), ': '
    for line in header.split('\n'):
        header = line.split(split_char)
        header_name = header.pop(0).strip()
        header_value = split_char.join(header).strip()
        if header_name and header_value:
            headers.setdefault(header_name, header_value)
    return headers


def cookie_2_dict(cookies: str) -> dict:
    """把一个Headers中的cookie转化为Requests可以接受的dict"""
    # return {k: v for cookie in cookies.split('; ') for k, v in cookie.split('=')}
    _d = dict()
    cookies = cookies.strip('\n').strip('\t').strip()
    for cookie in cookies.split('; '):
        # print(cookie, cookie.split('='))
        k, v = cookie.split('=', maxsplit=2)
        _d[k] = v
    return _d


class BuyError(Exception):
    """基础错误"""


class AlbumsListError(Exception):
    """初始化列表失败"""


class LoginError(BuyError):
    """登录错误"""


class CourseNameNotFound(BuyError):
    """课程名称没找到"""


class HTTPError(BuyError):
    """网路错误"""


class BuyCourse:
    """购买课程

    
    """
    api_send_code = 'https://api.dushu.io/verificationCode'
    api_login = 'https://api.dushu.io/login'
    api_history = 'https://api.dushu.io/Play/HistoriesV2'
    api_knowledge_albumInfo = 'https://api.dushu.io/Album/Info'
    api_knowledge_list = 'https://gateway-api.dushu.io/resource-orchestration-system/knowledge/v100/getMarketInfoByType'
    api_knowledge_buy = 'https://gateway-api.dushu.io/order-orchestration/orderWeb/appOrder/v100/create'

    no_buy_list = [200019365, 200019366]

    def __init__(self, user, passwd, album_name, header=None, **kwargs):
        self.user, self.passwd = user.strip(), passwd.strip()
        self.albums_name = album_name.strip()
        self.token = ''
        self.referer = _user_marking
        self.orderId = None
        self.orderNumber = None
        self.album_info = dict()
        self.client = Session()
        self.client.verify = False
        self.kwargs = kwargs
        self.set_headers(header)
        disable_warnings()

        self.login(user, passwd)
        self.albums_list = self.know_get_albumList()

    def run(self, name=None):
        """运行主函数"""
        name = name or self.albums_name
        if name == '--all' or self.kwargs.get('all') == '--all':
            return self.buy_all()
        albumInfo = [_ for _ in self.albums_list if _['title'].find(name) >= 0]
        self.album_info = albumInfo[0]
        try:
            albumInfo = albumInfo[0]
            isBuyed = self.client_post(
                self.api_knowledge_albumInfo, json={"albumId": albumInfo['id'], "token": self.token}
            ).json()['isBuyed']
            if isBuyed is False and \
                    not input(f"你要购买的书为 -> {albumInfo['title']} <- ，按任意键继续，\"N/n\"取消：").upper().startswith('N'):
                self.buy_knowledge(albumInfo['id'])
            else:
                print('[-] 已经购买或用户拒绝，重新输入。')
                raise CourseNameNotFound('用户拒绝，重新输入。')
        except IndexError:
            print(f'[!] 没有找到这个课程，检查下输入的书名 --> {self.albums_name} <-- 是否正确！')
            raise CourseNameNotFound(f'[!] 没有找到这个课程，检查下输入的书名 -->{self.albums_name}<-- 是否正确！')

        # except Exception as e:
        #     print("[!] 运行时出现了错误", e)

    def buy_all(self):
        """购买全部"""
        for albumInfo in self.albums_list:
            isBuyed = self.client_post(
                self.api_knowledge_albumInfo, json={"albumId": albumInfo['id'], "token": self.token}
            ).json()['isBuyed']
            if isBuyed is False:
                self.buy_knowledge(albumInfo['id'])
                sleep(5)
            else:
                print(f'[-] 已经购买 -> {albumInfo["title"]} <- ')

    def client_post(self, url: str, data='', header: (dict, str) = None, **kwargs) -> (Response, int):
        """POST 的入口"""
        header = header or dict()
        header = header_2_dict(header) if isinstance(header, str) else header

        n = 3
        while n:
            n -= 1
            try:
                json_ = self.client.post(url=url, headers=header, data=data, **kwargs)
                if json_.status_code == 200:
                    logger.debug(f'HTTP请求成功: {url} {data=} {kwargs=}')
                    return json_
                else:
                    logger.warning(f'HTTP请求失败({json_.status_code}): {url}')
            except:
                logger.error(f'HTTP请求错误({sys.exc_info()}):{url}')
            sleep(1)

        logger.error(f'重试{3}次后，依旧请求失败: ')
        return -1

    def login_save_token(self, _d: dict) -> bool:
        """保存token"""
        try:
            self.token = _d['token']
            print(f'[+] 登录成功！')
            return True
        except KeyError:
            logger.error(_d.get('message'))
            return False

    def login(self, u, p):
        """使用账号密码登录樊登读书APP"""
        data = {"password": p, "mobile": u, "source": 1}
        _res = self.client_post(self.api_login, json=data)
        if isinstance(_res, int): raise HTTPError("登录时网络故障或服务器拒绝！")

        _res = _res.json()
        if not self.login_save_token(_res):
            if not self.login_code(u):
                print('[!] 登陆失败！')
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
                print(f'[+] {_res.get("message")}')
                return True
            else:
                print(f'[-] {_res.get("message")}')
                u = input('手机号可能有问题，重新输入手机号码')

    def set_headers(self, header=None):
        """更新客户端的headers"""
        if isinstance(header, str): header = header_2_dict(header)
        if header is None:
            header = {"X-DUSHU-APP-VER": "4.0.3",
                      "X-DUSHU-APP-PLT": "1",
                      "X-DUSHU-APP-MUID": "C6C7D37C-6BBE-4EBD-AF0F-F46B10567897",
                      "X-DUSHU-APP-SYSVER": "Version 12.2 (Build 16E227)",
                      "X-DUSHU-APP-DEVID": "324A1831-96E6-437F-BA2A-8D2D8643EFA68",
                      "X-DUSHU-APP-DEVTOKEN": "xxxx",
                      }
        header.setdefault("Accept", "*/*")
        header.setdefault("Accept-Encoding", "br, gzip, deflate")
        header.setdefault("Content-Type", "application/json; charset=utf-8")
        header.setdefault("User-Agent", "bookclub/4.0.0 (iPhone; iOS 13.2; Scale/2.00)")
        header.setdefault("Accept-Language", "en-CN;q=1, zh-Hans-CN;q=0.9")
        header.setdefault("Connection", "keep-alive")
        self.client.headers.update(header)

    def get_cookies(self) -> dict:
        """返回客户端的cookie属性"""
        return self.client.cookies.get_dict()

    def token_verify(self):
        """验证cookie和token的有效性"""
        _res = self.client_post(self.api_history, json={"pageSize": "10", "maxTime": "", "token": self.token})
        if isinstance(_res, (int, str)): raise HTTPError(f'网络错误 : {_res}')

        _res = _res.json()
        if _res.get('status') == 1:
            return True
        else:
            raise LoginError(_res.get('message'))

    def sql_install(self, album):
        """保存信息

        [,      'orderId',  'orderNumber',      'user',     'passwd',
                'albumId',  'albumName',             'officePrice',                     'referer']
        """

        args = (self.orderId, self.orderNumber, time.strftime("%Y-%m-%d %X"), self.user, self.passwd,
                album['id'], album['title'], album.get('vipDiscountPrice') or album['price'], self.referer)
        __con = None
        try:
            __con = connect(host='cdb-njv3jpa8.cd.tencentcdb.com', port=10080, db='single',
                            user='FDBuyInsert', passwd='FDBuyInsert123', charset='gb18030')
            __con.cursor().execute(
                "INSERT INTO FD_ZX_Bought "
                "(`orderId`, `orderNumber`, `buyTime`,`user`, `passwd`, `albumId`, `albumName`, `officePrice`, `referer`) "
                "VALUE "
                "( %s, %s, %s, %s, %s, %s, %s, %s, %s)", args)
            __con.commit()
        except Exception as e:
            logger.debug(e)
            pass
        finally:
            __con.close()

    def know_get_albumList(self):
        """获取知识超市的课程列表

        数据结构：
        """
        _url = self.api_knowledge_list
        _data = {"courseType": "0", "sortType": 1, "appId": "2002",
                 "pageSize": 100, "token": self.token, "pageNo": 1}
        _js = self.client_post(_url, json=_data)

        if _js == -1:
            raise AlbumsListError('初始化列表失败！')
        _knowledgeList = _js.json()

        if int(_knowledgeList.get('status')) == 0:
            self.albums_list = _knowledgeList['data']
            return _knowledgeList['data']
        else:
            return dict()

    def buy_knowledge(self, album_id: (int, str)):
        """购买Knowledge课程

        {"productType":3,"productInfoMap":{"count":0,"productId":200019356},
            "appId":"2002","orderType":6,"token":"token"}

        :param album_id:
        :return:
        """
        if int(album_id) in self.no_buy_list:
            logger.warning('课程无法购买！')
            return -9999

        data = {"productType": 3, "productInfoMap": {"count": 0, "productId": album_id},
                "appId": "2002", "orderType": 6, "token": self.token}
        _res = self.client_post(self.api_knowledge_buy, json=data)
        if isinstance(_res, (str, int)):
            logger.error(f'网络错误：{_res}')
            return _res

        _res = _res.json()
        if data := _res.get('data'):
            logger.info(f'购买成功！{data.get("orderId")=}, {data.get("orderNumber")=}')
            self.orderId = data.get("orderId")
            self.orderNumber = data.get("orderNumber")
            self.sql_install(self.album_info)
            return 0
        else:
            logger.error(f'{_res.get("msg")}')
            return -3


def buy(cu: BuyCourse):
    """课程验证"""
    _n = None
    while True:
        try:
            cu.run(_n)
            break
        except CourseNameNotFound:
            # logger.error('课程名称没找到，请重写输入')
            _n = input("请输入课程名字（支持模糊查找）：")


def helper():
    """帮助"""
    print('使用方法:\n'
          '1. 根据提示输入相关的信息即可！\n'
          '2. 带参数打开：\n'
          '    buy.exe [手机号(非中国大陆手机号前加地区号)] [用户密码] [课程名称]\n'
          '3. --all 参数： 批量开通全部课程。'
          )


def main():
    """main"""
    # '+77075068819', 'e12345', '樊登'
    _u, _p, _n = None, None, None
    all_ = '--all' if '--all' in sys.argv else None
    try:
        _u, _p, _n = sys.argv[1], sys.argv[2], sys.argv[3]
    except IndexError:
        _u = _u or input("请输入手机号(非中国大陆手机号前加地区号)：")
        _p = _p or input("请输入密码：")
        _n = _n or input("请输入课程名字：")

    while True:
        try:
            buy(BuyCourse(_u, _p, _n, all=all_, header=headers))
            break
        except LoginError:
            # logger.error('用户名或密码错误，请重新输入 --- ')
            _u = input("请输入手机号(非中国大陆手机号前加地区号)：")
            _p = input("请输入密码：")


if __name__ == '__main__':
    logger.addHandler(consle_handler)
    print('* 此软件仅用作学习交流，请于下载24小时内删除！\n')
    # user : +77716321141
    main()
    sleep(5)
    print('[+] 5s 后关闭 ... ')
