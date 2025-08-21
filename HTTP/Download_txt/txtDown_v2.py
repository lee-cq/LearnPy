#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : txtDown_v2.py
@Author     : LeeCQ
@Date-Time  : 2019/12/15 16:41

采用新的数据库链接方式：   数据库连接池
    修改  - 字符集 GB18030 变字节长度；1/2/4   2019/12/18

"""

import os
import sys, logging
from pathlib import Path

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] [%(funcName)s:%(lineno)d] <%(threadName)s:%(thread)d> [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式

logger.setLevel(logging.DEBUG)  # 设置日志文件等级
# logger.addHandler(consle_handler)  #

import json
import warnings
import requests
import urllib3
import time
import bs4
import re
import threading
from HTTP.Download_txt.Error import *
from HTTP.Download_txt.txtDown_sql import SQLDownTxt

# from sqllib.MySQL.tencent_MySQL import TencentMySQL
set_body_replace = {}


class DownloadTXT:
    """下载小说：biqumo.com

    :param retry: IO流错误重试次数，默认：5次。
    :param timeout: requests 请求的超时时间，默认：10s。
    :param max_thread: 允许的最大线程数，默认：30。
    :param debug: 遇到网络传输错误时是否终止，默认False。
    :param warning: 是否允许输出Warning信息，默认：False。
    :param log_path: log文件的储存位置，默认: ./sup/txtDownload.log。
    :param html_encode: 网页编码, 默认: utf8。
    """
    HEADER = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
        'Accept-Encoding': 'gzip, deflate',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36 Edg/113.0.1774.35'
    }
    replace = json.loads(open('./common_param.json', 'r', encoding='utf8').read())['replace_list']

    def __init__(self, retry=5, timeout=10, max_thread=30, html_encode='gbk',
                 debug=False, warning=False, log_path=None, is_combine=False,
                 sql_user='book', sql_pw='book123456', sql_db='book',
                 ):
        self.sql_user = sql_user
        self.sql_pw = sql_pw
        self.sql_db = sql_db
        self.retry = retry
        self.debug = debug
        self.html_encode = html_encode
        self.timeout = timeout
        self.max_thread = max_thread
        self.is_combine = is_combine
        self.log_path = './sup/txtDownload.log' if not log_path else log_path
        self.url_catalogue = ''
        self.url_host = ''
        self.session = requests.session()
        self.session.headers = self.HEADER
        self.session.verify = False

        if not os.path.exists(os.path.dirname(self.log_path)):
            os.mkdir(os.path.dirname(self.log_path))
        self.log()

        if not warning:
            warnings.filterwarnings("ignore")

        self.not_download = []
        self.sql = self.set_sql()

    def get_host(self):
        """获取URL的Host"""
        _l = self.url_catalogue
        if self.url_catalogue == '':
            return ''
        elif self.url_catalogue.lower().startswith('http'):
            return _l[:8] + _l[8:].split('/')[0]

    def set_sql(self, usr='', pw='', db='', threader=1):
        """设置SQL句柄"""
        _sql = SQLDownTxt(usr or self.sql_user, pw or self.sql_pw, db or self.sql_db)
        _ = None if threader != 1 else _sql.pooling_sql(min_cached=5, max_connections=self.max_thread)
        self.sql = _sql
        return _sql

    def set_use_db(self, db_name):
        """设置数据库"""
        self.sql.set_use_db(db_name)
        logger.warning(f'已经切换到数据库：{db_name}')

    def log(self, log_path=None):
        """创建日志文件"""
        log_path = log_path or self.log_path

        file_handler = logging.FileHandler(f"{log_path}", encoding='utf8')
        file_handler.setFormatter(formatter)  # 日志文件的格式
        logger.setLevel(logging.DEBUG)  # 设置日志文件等级
        logger.addHandler(file_handler)  #

    def set_IsCombine(self, is_combine: bool):
        """是否合并"""
        self.is_combine = is_combine

    def set_timeout(self, timeout: int):
        """设置超时"""
        self.timeout = timeout

    def set_maxThread(self, max_thread: int):
        """设置最大线程"""
        self.max_thread = max_thread

    def set_retryTimes(self, retry: int):
        """设置重试次数"""
        self.retry = retry

    def create_txt(self, table_name):
        """创建数据库"""
        _c = (f"CREATE TABLE IF NOT EXISTS `{table_name}` ( "
              f"idd     INT(10)     NOT NULL    UNIQUE, "
              f"url     VARCHAR(50)     NOT NULL    UNIQUE, "
              f"title   VARCHAR(99), "
              f"body    VARCHAR(16000)"
              f" ) ")
        return self.sql.create_table(_c)

    @staticmethod
    def body_replace(_body: str):
        """Body 销字"""
        for i in set_body_replace:
            _body.replace(*i)
        return _body

    def url_join(self, href: str):
        """URL拼接"""
        if href.lower().startswith('http'):
            return href
        elif href.startswith('/'):
            return self.url_host + href
        else:
            return self.url_catalogue + href

    def re_chapter(self, _text):
        """可重写的模块 -> <-

        :param _text: 小说页面的网页源码
        :return: 小说的章节名称，章节内容
        """
        _bs4 = bs4.BeautifulSoup(_text, 'lxml', from_encoding=self.html_encode)
        title = _bs4.select('div.content > h1')[0].text
        body = _bs4.select('div.content > div.showtxt')[0].text  # 找到列表 -> str
        return title, body

    @staticmethod
    def re_chapter_re(text):
        """"""
        title = re.findall(r'<h1>(.*?)</h1>', text)[0]
        body = re.findall(r'</script><br />(.*?)<script>read3\(\);</script>', text)[0]
        body.replace('<br />', '\n').replace('&nbps;', '')
        return title, body

    @staticmethod
    def re_catalogue(_text):
        """解析目录："""
        _bs4 = bs4.BeautifulSoup(_text, 'lxml')
        book_name = _bs4.select('div.book > div.info > h2')[0].text
        _text = str(_bs4.select('div.listmain > dl')[0])  # 找到列表 -> str
        _text = _text[_text.rfind('</dt>') + 4:]  # 删除 ‘最新章节’模块
        return book_name, re.findall('<a href="(.*?)">(.*?)</a>', _text)
        # return 书名, (url, 章节名)

    @staticmethod
    def __format_replace(s: str):
        _l = [x.strip() for x in s.split('\n')]
        return [x for x in _l if x != '']

    def __requests_get(self, _url: str, header: dict):
        """取得requests.get和所用的时间；
        ！！ 此函数仅限 - __requests_200()调用 ！！

        :return: response 对象, 运行时间
        """
        start: float = time.time()
        header.setdefault('Host', _url.split('/')[2])

        urllib3.disable_warnings()
        try:
            _res = self.session.get(_url, verify=False, timeout=self.timeout)

            return _res.status_code, _res, time.time() - start
        except requests.exceptions.ProxyError as _e:
            raise _e
        except Exception as _e:
            logger.error(f'Requests Error: {_e}')
            return -1, f'{_e}', 0  # 占位， 否则会出现错误

    def __requests_200(self, _url, header):
        """判断页面返回码；返回结果"""
        n = self.retry
        while n:
            n -= 1
            status_code, __page, _runtime = self.__requests_get(_url, header)
            if status_code == 200:
                if __page.content is not None:  # v2 排除200返回，但body=0
                    __page.encoding = self.html_encode
                    return __page.text, _runtime

            logger.warning(f'非200返回：{status_code}: {_url}')
            if status_code == 403:
                logger.warning(f'403: {_url}')
                logger.warning(f'403 REQUEST Headers: {json.dumps(dict(__page.request.headers), ensure_ascii=False, indent=2)}')
                logger.warning(f'403 RESPONSE Headers: {json.dumps(dict(__page.headers), ensure_ascii=False, indent=2)}')
                logger.debug(f'{_url} > {__page.text}')
            time.sleep(1)
        if not self.debug:
            raise RetryTimeout(f"重试次数用尽:{_url}")
        else:
            logger.error(f"重试次数用尽:{_url}")
            self.not_download.append(_url)
            return f"重试次数用尽:{_url}", -1

    def __re_mainBody(self, _text):
        title, body = self.re_chapter(_text)

        body = str(body.replace('<br>', '\n'))
        body = body.replace('\r', '\n')
        body = body.replace('  ', '')
        return title, body

    @staticmethod
    def __get_idd(url_):
        """章节ID"""
        return url_.split('/')[-1].split('.')[0]

    def __format_sql(self, chap):
        """SQL导入格式化"""
        _d = dict(chap)
        urls_, titles_ = list(_d.keys()), list(_d.values())
        return [self.__get_idd(url_) for url_ in urls_], urls_, titles_

    def combine(self):
        """合并所有的txt"""
        txt_path = Path(f'{self.book_name}.txt')
        result = self.sql.select(self.book_name, ['title', 'body'], ORDER='`idd`')
        logger.info(f'合并下载，%s, 共 %d 章。', self.book_name, len(result))

        if txt_path.exists():
            logger.warning('文件 %s 已经存在，将重写 ...', txt_path.absolute())

        _s = '\n\n'.join(
            f'{title}\n{body}' if not body.startswith(title) else f'{body}'
            for title, body in result
        )

        txt_path.write_text(_s, encoding='gbk')

    def _run_init_text(self, catalogue_text):
        book_name, chapter_list = self.re_catalogue(catalogue_text)
        self.book_name = book_name
        self.create_txt(book_name)
        _idd, _url, _title = self.__format_sql(chapter_list)
        assert len(_idd) == len(_url)
        assert len(_url) == len(_title)
        logger.info(f"书名：{book_name}，共找到{len(_title)}章。")
        logger.info(f"更新数据库——")
        logger.debug(f'章节信息: \n%s', '\n'.join(f'{i}' for i in zip(_title, _url)))
        self.sql.insert(book_name,
                        ignore_repeat=True,
                        idd=_idd,
                        url=_url,
                        title=_title
                        )
        return chapter_list

    def _run_init(self, catalogue_url):
        """初始化书籍目录信息

        :param catalogue_url: 书籍的目录页
        :return 章节列表 [(章节URL, 章节名称), ]

        """
        logger.info("正在采集书籍信息...")
        text, runtime = self.__requests_200(catalogue_url, self.HEADER)
        if runtime >= 0:
            return self._run_init_text(text)
        else:
            return []

    @staticmethod
    def kill_unGBK(s: str):
        """移除字符串s 中无法使用GBK编码的字符

        :returns 新字符串，移除的非GBK数量
        """
        s = list(s)
        new, unGBK = '', 0
        for per in s:
            try:
                __t = per.encode('gbk').decode('gbk')
                new += __t
            except:
                unGBK += 1
        new.encode('gbk')
        return new, unGBK

    def _run_body(self, url_: str):
        """子线程的入口：下载body；

        1. 获取页面
        2. 解析页面
        3. 上传数据库
        :param url_: 文章的url
        :return: 0 or Error
        """
        text_, runtime = self.__requests_200(url_, self.HEADER)
        if runtime >= 0:
            title, body = self.__re_mainBody(text_)
            if len(body) < 5:
                logger.error(f"文章的Body长度：{len(body)}小于预期长度{5}")
                raise BodyLenError(f"文章的Body长度：{len(body)}小于预期长度{5}, {url_ = }")
            body = body.replace(url_, 'url_')
            for _r in self.replace:
                body = body.replace(_r, '')
        else:
            self.not_download.append(url_)
            logger.error(f"URL:{url_}请求超时，错误返回！")
            raise TimeoutError(f"URL:{url_}请求超时，错误返回！")

        body, unGBK = self.kill_unGBK(body)
        if unGBK > 0:
            logger.warning(f'{self.book_name}-{title}包含{unGBK}个非GBK字符。')
        try:
            body = body.encode('gbk')
        except:
            logger.error('依旧出现了非GBK字符：')
            raise
        try:
            self.sql.update(table=self.book_name,
                            where_key='idd',
                            where_value=self.__get_idd(url_),
                            body=str(body, encoding='gbk')
                            )
            logger.info(f"{title} 写入数据库成功")
        except Exception as _e:
            logger.error(f"更行数据错误，可能是字符编码的问题；{title}: {_e}")
            if self.debug is True:
                raise _e

    def __thread_wait(self, option: int or bool):
        while True:
            threadList = [t.getName() for t in threading.enumerate()]
            threadList.pop(0)
            if self.debug:
                print(f"\r[{time.strftime('%H:%M:%S')}]正在下载 {len(threading.enumerate()) - 1} 个项目："
                      f"{', '.join(threadList)}",
                      end=' ', flush=True)
            else:
                print(f"\r[{time.strftime('%H:%M:%S')}]正在下载 {len(threading.enumerate()) - 1} 个项目：",
                      end='')
            if option:  # 等待添加线程
                if len(threading.enumerate()) <= self.max_thread + 1:
                    return 0
            else:  # 等待所有线程执行完毕
                if len(threading.enumerate()) == 1:
                    return 0
            time.sleep(1)

    def _run_thread(self, host, catalogue_list):
        print(catalogue_list)
        for title, url in catalogue_list:
            url = url if url.upper().startswith('HTTP') else host + url
            threading.Thread(target=self._run_body, args=(url,), name=title).start()  # 添加启动线程
            self.__thread_wait(1)
        self.__thread_wait(0.1)  # 等待所有的线程执行完毕。
        print()
        return 0

    def run_with_text(self, host, catalogue_text):
        """多线程下载内容"""
        self._run_init_text(catalogue_text)
        catalogue_list = self.sql.select(self.book_name, 'title', 'url', WHERE='body is null', )
        if len(catalogue_list) == 0:
            return 0, "书籍已经全部下载"
        # 多线程 下载 body
        status = self._run_thread(host, catalogue_list)

        if status == 0 and self.is_combine:
            logger.info(f'合并下载，{self.book_name}')
            return self.combine(), '写入字符数'
        elif status == 0 and not self.is_combine:
            return 0, '不执行合并返回'
        else:
            raise DownloadTXTError(f'{self.book_name}.run()-出现错误的返回码：应该：0 得到：{status}')

    def run(self, catalogue_url):
        """下载一本书,给定可以解析的目录URL"""
        logger.info('采集目录URL: %s', catalogue_url)
        host = '/'.join([x for x in catalogue_url.split('/')[:3]])
        self.url_catalogue = catalogue_url
        self.url_host = host
        catalogue_list = self._run_init(catalogue_url)
        if len(catalogue_list) <= 0:
            return -1
        # 排除已经下载的项目 - 从数据库读取body=null的行
        catalogue_list = self.sql.select(self.book_name, ['title', 'url'], WHERE='body is null', )
        # 多线程 下载 body
        if self.max_thread >= 2:
            status = self._run_thread(host, catalogue_list)
        else:
            for title, url in catalogue_list:
                url = url if url.upper().startswith('HTTP') else host + url
                self._run_body(url_=url)
                time.sleep(0.1)
            status = 0

        if status == 0 and self.is_combine:
            logger.info(f'准备合并 - %s', self.book_name)
            return self.combine(), '写入字符数'
        elif status == 0 and not self.is_combine:
            return 0, '不执行合并返回'
        else:
            raise DownloadTXTError(f'{self.book_name}.run()-出现错误的返回码：应该：0 得到：{status}')

    def test_sql(self):
        """启用测试数据库"""
        self.sql.set_use_db('test')


if __name__ == '__main__':
    # _url = 'https://www.biqumo.com/8_8521/'
    # DownloadTXT(html_encode='gbk').test()
    a = DownloadTXT(html_encode='gbk', timeout=2000, retry=10)
    a.set_use_db('test')
    # a._run_body('https://www.biqumo.com/0_37/4509361.html')
    a.run('https://www.biqumo.com/8_8497/')
