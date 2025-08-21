#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : oneCloud_v2
@Author     : LeeCQ
@Date-Time  : 2020/2/10 22:41

采用新框架 - selenium + chrom 做浏览器的自动解析

"""
import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
logger.addHandler(consle_handler)  # 添加控制台

from selenium.webdriver import Chrome, ChromeOptions, ActionChains
from selenium.common.exceptions import *
import requests, urllib3, urllib
import os, tempfile, json, time, inspect


def get_function_name():
    """获取正在运行函数(或方法)名称"""
    return inspect.stack()[1][3]


class OneCloudError(Exception): pass


class LoginError(OneCloudError): pass


class AddTaskError(OneCloudError): pass


class TaskChooseError(AddTaskError): pass


class One_downChoose:
    all: str = 'all'
    movie: str = 'movie'
    size: int = 0


class WKY:
    URLProtocol = {
        'HTTP', 'HTTPS', 'FTP', 'FTPS', 'thunder', 'THUNDER', 'magnet', 'MAGNET', '【迅雷口令#',
    }

    movie_list = {
        'AVI', 'MOV', 'QT', 'ASF', 'RM', 'NAVI', 'DIVX', 'MPEG', 'MPG', 'DAT',
        'MP4', 'RAM', 'RA', 'RMVB', 'WMV', 'MKV',
    }

    class id:
        user = 'al_u'
        passwd = 'al_p'
        iframe_login = 'loginIframe'
        auth_login = 'al_remember'

    class ClassName:
        text_url = 'href-text'
        button_addTask = 'btn-add-task'
        add_to_wanke = 'addto-wanke'
        choose_all = 'choose-all'
        choose_name = 'task-name'
        choose_size = 'size'
        auth_login = 'chk'
        err_invalid_link = 'warn'
        err_parse = 'error-warn'
        err_exist = 'error-warn'

    class name:
        iframe_login = 'loginIframe'


class OneCloud:
    """采用框架完成自动化添加记录 """

    URL_APP = 'https://h5-ocapp.onethingpcs.com/vPages/webapp/'
    URL_ADD = 'https://h5-ocapp.onethingpcs.com/vPages/webapp/#/addTask'
    F_COOKIE = 'selenium-v2.cookie'

    def __init__(self, user: str = '', passwd: str = '', down_mode: One_downChoose = 'all',
                 executable_path='chromedriver.exe',
                 use_cookie: bool = True, cookie_path: str = None,
                 browser_headless: bool = False, browser_maximized: bool = False,
                 browser_incognito: bool = False, browser_js: bool = True,
                 browser_ua: str = None, browser_pic: bool = True,
                 browser_notifications: bool = True,
                 ):
        """参数说明：

        :param user: 账户
        :param passwd: 密码
        :param down_mode: 下载模式：全下，下视频， 下大于指定的大小，下指定的后缀名
        :param executable_path: chromedriver可执行程序的位置。
        :param use_cookie: 是否使用cookie登录。
        :param cookie_path: cookie文件的位置
        :param browser_headless: 隐藏窗口
        :param browser_maximized: 窗口最大化
        :param browser_incognito: 使用无痕模式
        :param browser_js: 是否使用JS
        :param browser_ua: 使用给定的浏览器UA
        :param browser_pic: 是否加载图片
        :param browser_notifications: 是否加载弹窗
        """
        self.mode, self.use_cookie = down_mode, use_cookie
        self._create_path_cookie(cookie_path)
        self.links_timeout, self.links_error, self.links_success = set(), set(), set()
        __opt = self._option(headless=browser_headless,
                             maximized=browser_maximized,
                             js=browser_js, ua=browser_ua,
                             incognito=browser_incognito,
                             pic=browser_pic,
                             notifications=browser_notifications,
                             )
        self.browser = Chrome(executable_path=executable_path,
                              options=__opt
                              )
        if user:
            self.login(user, passwd)

    def _create_path_cookie(self, cookie_path):
        if cookie_path:
            if os.path.isfile(cookie_path):
                self.F_COOKIE = cookie_path
            else:
                os.makedirs(cookie_path, exist_ok=True)
                self.F_COOKIE = os.path.join(cookie_path, self.F_COOKIE)
        else:
            self.F_COOKIE = os.path.join(tempfile.gettempdir(), self.F_COOKIE)
        logger.debug(f'COOKIE文件的位置：{self.F_COOKIE}')

    def _option(self, headless, maximized, incognito, js, ua, pic, notifications):
        option = ChromeOptions()
        if headless:
            option.headless = headless
            option.add_argument('--disable-gpu')
        if maximized: option.add_argument('-start-maximized')
        if incognito: option.add_argument('–incognito')
        if not js: option.add_argument('–disable-javascript')
        if ua is not None: option.add_argument(f'–user-agent="{ua}"')
        if not pic:
            prefs = {'profile.default_content_setting_values': {'images': 2}}
            option.add_experimental_option('prefs', prefs)
        if not notifications:
            prefs = {'profile.default_content_setting_values': {'notifications': 2}}
            option.add_experimental_option('prefs', prefs)
        return option

    def login(self, user, passwd) -> int:
        # self.login_cookies(user, passwd)  cookie会失效
        self.browser.get(self.URL_APP)
        # 从cookie登录：
        if self.login_cookie():
            # cookie登录失败了
            self.browser.implicitly_wait(10)
            self.browser.switch_to.frame(self.browser.find_element_by_name('loginIframe'))
            self.browser.find_element_by_id('al_u').send_keys(user)  # 添加用户名
            self.browser.find_element_by_id('al_p').send_keys(passwd)  # 添加密码
            time.sleep(0.5)
            self.browser.find_element_by_id('al_remember').click()  # 记住登录状态
            self.browser.find_element_by_id('al_submit').click()  # 点击登录按钮
            self.browser.implicitly_wait(5)
            time.sleep(2)
        try:
            if self.browser.get_cookie('error')['value'] == 'success':
                logging.info('登录成功！')
                self._save_cookie()
                return 0
            else:
                _msg = (f"{self.browser.get_cookie('error')['value']}："
                        f"{self.browser.get_cookie('error_description')}")
                logger.error(_msg)

        except TypeError:
            logger.warning(f"Cookies设置错误 尝试检查验证码...")
        except ElementClickInterceptedException as e:
            logger.warning(f'元素被截获：{e}\n'
                           f'https://blog.csdn.net/WanYu_Lss/article/details/84137519'
                           )

    def login_cookie(self, cookie_path: str = None) -> int:
        if self.use_cookie is False:
            return 1
        cookie_path = cookie_path or self.F_COOKIE
        try:
            with open(cookie_path, 'r') as fc:
                cookies = json.load(fc)
            for cook in cookies:
                try:
                    cook.pop('expiry')
                except:
                    pass
                self.browser.add_cookie(cook)  # 遍历添加cookie
            self.browser.get(self.URL_APP)
            if str(self.browser.current_url).endswith('tasks'):  # 验证
                logger.info(f'使用cookies登录成功')
                return 0
        except FileNotFoundError:
            logger.warning(f'没有找到cookies文件，准备账号密码登录 ... ')
            return -1
        except InvalidCookieDomainException:
            logger.warning(f"cookies的Domain不在当前页面中：\n"
                           f"试图在不同的domain而不是目前的URL中添加一个cookie时抛出异常")
            return -2
        except Exception as e:
            logger.error(f"在\"{get_function_name()}\"中出现了未采集的错误：\n{e}")
            return -999

    def login_identifying_code(self):
        """验证码识别模块"""
        time.sleep(0.5)
        self.browser.implicitly_wait(5)
        try:
            self.browser.find_element_by_xpath('//h3[@class="tit" and @id="picTitle"]')
        except Exception as e:
            logger.error(f"在\"{get_function_name()}\"中出现了未采集的错误：\n{e}")
            return -999

    def _save_cookie(self):
        with open(self.F_COOKIE, 'w') as fc:
            json.dump(self.browser.get_cookies(), fc, indent=2)

    def add_task(self, url, mode: One_downChoose = None):
        # 验证URL的合法性 支持HTTP、FTP、电驴、磁力链接、Thunder、迅雷口令
        if not self._verify_url(url):
            return -1

        self.browser.get(self.URL_ADD)
        self.browser.implicitly_wait(3)
        # 检测页面
        if not str(self.browser.current_url).endswith('addTask'):
            logger.warning(f'没有登录或者账户信息失效! 当前页面：{self.browser.current_url}')
            return 1
        # 添加 task
        self.browser.find_element_by_class_name('href-text').send_keys(url)  # 添加URL

        # self.browser.find_element_by_class_name('btn-add-task').click()  # 点击确认
        ActionChains(self.browser).move_to_element(
            self.browser.find_element_by_class_name(WKY.ClassName.button_addTask)
        ).click().perform()
        self.browser.implicitly_wait(3)
        time.sleep(0.5)
        # 通过页面URL验证是否成提交url
        if _post := not self._verify_url_post(url):
            if not self._add_choose(mode):  # 选择内容 - 如果返回 0 ， 点击 > 添加到玩客云 <
                ActionChains(self.browser).move_to_element(
                    self.browser.find_element_by_class_name(WKY.ClassName.add_to_wanke)).click().perform()

                return self._verify_success(url)
            else:
                logger.warning(f'选择下载项的时候出错 ...')
                return -2
        else:
            return _post

    def _verify_success(self, url):
        n, e = 20, '循环中出现的异常：\n'
        while n:
            n -= 1
            try:
                if self.browser.current_url.endswith('tasks'):
                    logger.info(f'添加成功!')
                    self.links_success.add(url)  # 添加成功列表
                    return 0
                _div = self.browser.find_element_by_class_name(WKY.ClassName.err_exist)
                if _div.is_displayed():
                    if _div.find_element_by_class_name('icon-warn'):  # 两种情况 - 已存在 | 添加失败
                        self.links_timeout.add(url)
                        logger.warning('当前链接已经存在下载列表中 . ')  # 文字的获取
                        return 2
            except NoSuchElementException:
                pass
            except Exception as _e:
                e += f'{_e}\n'
            time.sleep(0.5)
        logger.warning(f'链接解析超时：{e if len(e) > 10 else ""}')
        self.links_timeout.add(url)
        return 1

    def _verify_url_post(self, url):
        n, e = 20, '循环中的错误：\n'
        while n:
            n -= 1
            try:
                if str(self.browser.current_url).endswith('choice'):
                    logger.info('链接解析成功 - > 跳转下载 .')
                    return 0
                if self.browser.find_element_by_class_name(WKY.ClassName.err_invalid_link).is_displayed():
                    logger.error(f'提交了无效的链接')
                    self.links_error.add(url)
                    return -1
                if self.browser.find_element_by_class_name(WKY.ClassName.err_parse).is_displayed():
                    logger.error(f'链接解析失败！')
                    self.links_error.add(url)
                    return -2
            except NoSuchElementException:
                pass
            except Exception as _e:
                e += f'{_e}\n'
            time.sleep(0.5)
        logger.warning(f'链接解析超时：{e if len(e) > 10 else ""}')
        self.links_timeout.add(url)
        return 1

    def _verify_url(self, url: str) -> bool:
        if url in self.links_error:
            logger.warning('此链接已经被标记为无效。')
            return False
        if url in self.links_success:
            logger.warning('已经添加过该文件')
            return False
        return True  # 可以继续

    def _add_choose(self, mode) -> int:
        """选择下载的内容"""
        if mode: mode = self.mode
        # +++++++++++++++++++++++++++++++++++++++++
        if mode == One_downChoose.movie:
            return self._add_choose_movie()
        # ========================================
        #             在这里添加下载模式
        #     elif mode ==  <??>: return
        # ========================================
        else:
            return self._add_choose_all()

    def _add_choose_all(self) -> int:
        all = self.browser.find_element_by_class_name(WKY.ClassName.choose_all)
        if all.get_attribute('textContent') == '全选':
            ActionChains(self.browser).move_to_element(all).click().perform()
        return 0

    def _add_choose_movie(self) -> int:
        return 0

    def quit(self):
        self.browser.quit()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.quit()
        if exc_type is not None:
            print(f"{exc_type = !s}\n{exc_val = !s}{exc_tb = !s}")


if __name__ == '__main__':
    self = OneCloud(user='tanswu5@126.com', passwd='t1234567',
                    use_cookie=True, cookie_path='./sup'
                    )
