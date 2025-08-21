#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : oneCloud_v1
@Author     : LeeCQ
@Date-Time  : 2020/2/9 18:08

由于签名无法解决，所以鸽子了

"""

import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

import requests, urllib3, urllib.parse
import time, json, os, tempfile


class OneCloudError(Exception): pass


class OneCloud:
    """玩客云通过网页添加下载驱动的API实现

    有两种web途径：
        1. PC客户端
        2. WEB-H5网页
            一次只添加一个

    1. 登录
    2. 提交链接
    3. 确认下载

    """

    HEADER = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/78.0.3904.108 Safari/537.36',
        'Connection': 'keep - alive',
        'Cache-Control': 'max-age=0',
        'Accept': '*/*'
    }

    H5_LOGIN = 'https://user1.onethingpcs.com/xluser.core.login/v3/login'
    H5_ADD = 'https://control-remotedl.onethingpcs.com/other/urlResolve?'
    H5_CONFIRM = 'https://control-remotedl.onethingpcs.com/createTask?'
    H5_LOGOUT = 'https://user1.onethingpcs.com/xluser.core.login/v3/logout'

    F_H5_COOKIE = tempfile.gettempdir() + 'oneCloud_h5.cookie'

    def __init__(self, user, passwd, retry=3, timeout=30, cookie_path: str = None):
        self.user, self.passwd = user, passwd
        self.retry, self.timeout = retry, timeout
        if not cookie_path:
            if os.path.isfile(cookie_path):
                self.F_H5_COOKIE = cookie_path
            else:
                os.makedirs(cookie_path, exist_ok=True)
                self.F_H5_COOKIE = os.path.join(cookie_path, 'oneCloudH5-cookie.json')

        self.httpClient = requests.Session()
        self.httpClient.verify = False
        self.httpClient.headers = self.HEADER
        urllib3.disable_warnings()

    def __request(self, url, header: dict = None, data: str = None, retry: int = None) -> str or requests.Response:
        """GET统一接口"""
        n, status_code, e = retry or self.retry, -1, ''
        if not header: header = dict()
        while n:
            n -= 1
            try:
                if data is not None:
                    _res = self.httpClient.post(url, data=data, headers=header, timeout=self.timeout, verify=False)
                else:
                    _res = self.httpClient.get(url, headers=header, timeout=self.timeout, verify=False)
                status_code = _res.status_code
                if _res.status_code == 200:
                    logger.debug(f'HTTP请求成功!')
                    return _res
                else:
                    logger.debug(f'HTTP非200返回: {status_code}')  # waring
            except Exception as _e:
                logger.debug(f'HTTP请求的过程中出现了意外：{_e}')
                e = _e
            time.sleep(5)
        logger.warning(f'')
        return str(status_code) + ': ' + str(e)

    def _request_get(self, url, header: dict = None, retry: int = None):
        return self.__request(url=url, header=header, retry=retry)

    def _request_post(self, url, data: str = '', header: dict = None, retry: int = None):
        # 添加data长度。
        if header is None: header = dict()
        header.setdefault('Content-Length', str(len(data)))
        return self.__request(url, data=data, header=header, retry=retry)

    def h5_login(self):
        return self.h5_login_index()

    def h5_add(self, url):
        return self.h5_add_index(url)

    def h5_login_cookie(self):
        with open(self.F_H5_COOKIE, 'r')as fc:
            self.httpClient.cookies.update(json.load(fc))

    def h5_login_index(self):
        """ 登录 """
        # 获取Cookie - deviceid
        self._h5_login_deviceid()
        header = {'Origin': 'https://user-static.onethingpcs.com',
                  'Content-Type': 'multipart/form-data; boundary=----WebKitFormBoundaryvYqRWBEyNGu5rKBG',
                  'Referer': 'https://h5-ocapp.onethingpcs.com/vPages/webapp/'
                  }
        data = f"""------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="appid"

22008
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="appName"

WEB-h5-ocapp.onethingpcs.com
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="deviceModel"

chrome/78.0.3904.108
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="deviceName"

PC-Chrome
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="hl"


------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="OSVersion"

Win32
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="provideName"

NONE
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="netWorkType"

NONE
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="providerName"

NONE
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="sdkVersion"

v4.1.16
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="clientVersion"

NONE
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="protocolVersion"

301
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="devicesign"

{self.httpClient.cookies.get('deviceid')}
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="platformVersion"

1
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="fromPlatformVersion"

1
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="format"

cookie
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="timestamp"

{str(time.time()).replace('.', '')[:13]}
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="userName"

{self.user}
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="passWord"

{self.passwd}
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="isMd5Pwd"

0
------WebKitFormBoundaryvYqRWBEyNGu5rKBG
Content-Disposition: form-data; name="creditkey"


------WebKitFormBoundaryvYqRWBEyNGu5rKBG--
"""
        _res = self._request_post(self.H5_LOGIN, header=header, data=data)
        if isinstance(_res, str):
            raise OneCloudError(f"登录时HTTP出现了错误：{_res}")  # 登录时HTTP异常返回。
        if self.httpClient.cookies.get('error_description') == 'Success':
            logger.info('登录成功！')
            return 0
        elif self.httpClient.cookies.get('error_description') == 'review_panel':  # 验证
            if not self._h5_login_verification(self.httpClient.cookies.get('reviewurl')):  # 插件 自动输入验证码。
                logger.info('登录成功！')
                # 保存cookies

                return 0
        else:
            print(self.httpClient.cookies.keys())
            errorInfo = self.httpClient.cookies.get('error_description') or self.httpClient.cookies.get('error')
            if not errorInfo and len(_res.text) > 0:
                page = json.loads(_res.text)
                errorInfo = page.get('errorDesc') or page.get('error_description') or page.get('error')
            raise OneCloudError(  # 登录异常
                f"登录失败：{errorInfo}"
            )

    def save_cookie(self):
        cookies = []
        for domain in self.httpClient.cookies._cookies.values():
            for path in domain.values():
                for cook in path.values():
                    cookies.append({
                        "domain": cook.DOMAIN,
                        "expiry": cook.expires,
                        "httpOnly": False,
                        "name": cook.name,
                        "path": cook.path,
                        "secure": cook.secure,
                        "value": cook.value
                    })
                    print(cookies)
        with open(self.F_H5_COOKIE, 'w')as fk:
            json.dump(self.httpClient.cookies.get_dict(), fk)
            logger.debug('更新本地cookie ... ')

    def _h5_login_verification(self, url):
        logger.error(f'登录时需要验证，但是还没有写...')
        raise ModuleNotFoundError('This Module is undefined.')

    def _h5_login_deviceid(self):
        """获取cookie - device id

        https://user1.onethingpcs.com/risk?cmd=report
        """
        url = 'https://user1.onethingpcs.com/risk?cmd=report'
        header = {
            'Connection': 'keep-alive',
            'Cache-Control': 'max-age=0',
            'Origin': 'https://h5-ocapp.onethingpcs.com',
            'Upgrade-Insecure-Requests': '1',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3',
            'Sec-Fetch-Site': 'same-site',
            'Sec-Fetch-Mode': 'nested-navigate',
            'Referer': 'https://h5-ocapp.onethingpcs.com/vPages/webapp/',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Cookie': 'appidstack=22008',
        }
        data = f'xl_fp_raw=TW96aWxsYS81LjAgKFdpbmRvd3MgTlQgMTAuMDsgV2luNjQ7IHg2NCkgQXBwbGVXZWJLaXQvNTM3LjM2IChLSFRNTCwgbGlrZSBHZWNrbykgQ2hyb21lLzc4LjAuMzkwNC4xMDggU2FmYXJpLzUzNy4zNiMjI3poLUNOIyMjMjQjIyM4NjR4MTUzNiMjIy00ODAjIyN0cnVlIyMjdHJ1ZSMjI3RydWUjIyN1bmRlZmluZWQjIyNmdW5jdGlvbiMjIyMjI1dpbjMyIyMjIyMjQ2hyb21pdW0gUERGIFBsdWdpbjo6UG9ydGFibGUgRG9jdW1lbnQgRm9ybWF0OjphcHBsaWNhdGlvbi94LWdvb2dsZS1jaHJvbWUtcGRmfnBkZjtDaHJvbWl1bSBQREYgVmlld2VyOjo6OmFwcGxpY2F0aW9uL3BkZn5wZGY7TmF0aXZlIENsaWVudDo6OjphcHBsaWNhdGlvbi94LW5hY2x%2BLGFwcGxpY2F0aW9uL3gtcG5hY2x%2BO1Nob2Nrd2F2ZSBGbGFzaDo6U2hvY2t3YXZlIEZsYXNoIDMyLjAgcjA6OmFwcGxpY2F0aW9uL3gtc2hvY2t3YXZlLWZsYXNofnN3ZixhcHBsaWNhdGlvbi9mdXR1cmVzcGxhc2h%2Bc3BsIyMjYjQzMjY1OThlNDI0MGQ0ZTAzMDA3ZTIyNjUwYjFlZjA%3D&xl_fp=cdfb7e333478af77fc59b22c26935b57&xl_fp_sign=ffa1cec147092eb1af4977602587943d&cachetime={int(time.time())}'
        _res = self._request_post(url=url, header=header, data=data)
        if isinstance(_res, (int, str)): raise OneCloudError(f"获取deviceId失败：{_res}")
        if self.httpClient.cookies.get('deviceid') is None: raise OneCloudError(f"client中没有正常保存deviceid")

    def h5_add_index(self, url):
        """云添加 - POST一个URL

        :param url: 添加一个URL到玩客云；支持[磁力链接, HTTP, 迅雷链接, ]
        """
        req_url = self.H5_ADD  #
        data = 'url=' + urllib.parse.quote(url, safe='')
        header = {
            'Referer': 'https://h5-ocapp.onethingpcs.com/vPages/webapp/',
            'Origin': 'https://h5-ocapp.onethingpcs.com',
            'Accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Sec-Fetch-Site': 'same-site',
            'Sec-Fetch-Mode': 'cors',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'AUthorization': 'id=RD_00001,ts=1581224465'
        }
        _res = self._request_post(self.H5_ADD, data=data, header=header)
        if isinstance(_res, (int, str)):
            logger.error(f"HTTP错误造成添加任务失败：{url}")
            return -1
        if not self.h5_add_confirm(json.loads(_res.text)):
            logger.info(f"添加任务成功.{url}")

    def h5_add_confirm(self, task_info: dict, *args):
        """确认云添加 - POST

        可以尝试自定义下载位置 -
        POST JSON - {path: '位置'，
                    tasks: list[{gcid, filesize: url, cid}, {}, ...]
                    }
        """


class TestOenCloud(OneCloud):
    def __init__(self, user='tanswu5@126.com', passwd='t1234567'):
        super().__init__(user, passwd, cookie_path='./sup')


if __name__ == '__main__':
    logger.addHandler(consle_handler)  # 添加控制台
    t = TestOenCloud()
    t.h5_login()
    print(t.httpClient.cookies)
    print(t.save_cookie())
