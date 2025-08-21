#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : FD_v1.py
@Author     : LeeCQ
@Date-Time  : 2020/1/3 19:16

仅仅更新题录 - > 不下载源数据
"""
import logging
import sys
import time

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

__all__ = ['FDSQL', 'FanDengReader',
           'FanDengError', 'BooksListError', 'HTTPError', 'InitiativeException'
           ]

import requests, json, os, urllib3
from sqllib.MySQL import MyMySqlAPI


class FanDengError(Exception): pass


class InitiativeException(FanDengError): pass


class BooksListError(FanDengError): pass


class HTTPError(FanDengError): pass


#


class FDSQL(MyMySqlAPI):
    def __init__(self, warning=False, **kwargs):
        self.SQL_HOST = 't.sql.leecq.xyz'  # 主机
        self.SQL_PORT = 10080  # 端口
        self.SQL_USER = 'book'  # 用户
        self.SQL_PASSWD = 'book123456'  # 密码
        self.SQL_DB = 'book'  # 数据库
        self.SQL_CHARSET = 'gb18030'  # 编码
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
        self.create_table_FanDengReader()

    def create_table_FanDengReader(self):  # 下一个版本增加 - 思维导图(URL), 演讲实录的(Content)
        _c = ("`idd`              INT(4)    AUTO_INCREMENT , "
              "`bookID`           INT(5) UNIQUE NOT NULL  , "  # 1
              "`bookName`         VARCHAR(50)   NOT NULL  , "  # 2
              "`summary`          VARCHAR(100)            , "  # 3
              "`fragmentID`       VARCHAR(200)   NOT NULL  , "  # 4
              "`createTime`       BIGINT                   , "  # 5
              "`lastUpdateTime`   BIGINT                   , "  # 6
              "`coverURL`         VARCHAR(110)   NOT NULL  , "  # 7
              "`introduction`     MEDIUMTEXT             , "  # 8
              "`mp3URL`           VARCHAR(110)           , "
              "`m3u8URL`          VARCHAR(110)           , "
              " PRIMARY KEY ( `idd` )"
              )
        _a = "default charset=gb18030; "
        self.create_table(_c, table_name='Books', table_args=_a)


class FanDengClient:
    """模拟客户端"""

    def __init__(self):
        pass


class FanDengReader:
    """更新樊登读书的书籍信息；并更新到数据库，

    self.booksList(self): --> 获取书籍的列表 -> 访问 POST https://api.dushu.io/books

    self.book_oneDetail(self, book: dict, token=None):
        --> 获取一本书籍的详细信息：目的 GET - (mp3URL, m3u8URL)
        --> 访问 POST https://api.dushu.io/fragment/content
            -> book - {title: Any, contents: [{fragmentId}, ... ]}
            -> token - 会话token. <<< 需要配合cookie

    self.book_anyDetail(self):
        --> 生成器函数 << 遍历booksList

    self.save_bookInfo(self):
        --> 保存书籍信息到数据库

    """

    api_bookList = 'https://api.dushu.io/books'
    api_bookCount = 'https://api.dushu.io/fragment/content'

    def __init__(self, retry=5, timeout=30, debug_level=3, strict_mode=True,
                 token=None
                 ):
        self.retry = retry
        self.timeout = timeout
        self.debug_level = debug_level
        self.strict_mode = strict_mode
        # 本地文件准备
        os.makedirs('./sup', exist_ok=True)
        self.f_booksList = './sup/booksList.json'
        self.f_bookInfoList = './sup/bookInfoList.json'
        # 模拟客户端会话
        self.token = token
        self.client = requests.Session()
        self.client.verify = False
        # self.client.adapters.update({'DEFAULT_RETRIES': retry})
        self.client_set_header()
        # 数据库
        self.__sql = FDSQL()
        self.table_name = 'Books'

    def header_cookie(self):
        """樊登读书的Headers，"""
        pass

    def client_set_cookie(self, cookie=None):
        """"""
        if cookie is None:
            cookie = {

            }
        self.client.cookies(cookie)

    def client_set_header(self, header=None):
        if header is None:
            header = {"X-DUSHU-APP-VER": "4.0.0",
                      "X-DUSHU-APP-PLT": "1",
                      "X-DUSHU-APP-MUID": "C6C7D37C-6BBE-4EBD-AF0F-F46B10550697",
                      "X-DUSHU-APP-SYSVER": "Version 12.2 (Build 16E227)",
                      "X-DUSHU-APP-DEVID": "324A1831-96E6-437F-BA2A-8D2362AEFA68",
                      "X-DUSHU-APP-DEVTOKEN": "0e2928ab46bec662da25f277f6c12df89ea76b40a946e318473576209a676ec1",
                      }
        header.setdefault("Accept", "*/*")
        header.setdefault("Accept-Encoding", "br, gzip, deflate")
        header.setdefault("Content-Type", "application/json; charset=utf-8")
        header.setdefault("User-Agent", "bookclub/4.0.0 (iPhone; iOS 12.2; Scale/2.00)")
        header.setdefault("Accept-Language", "en-CN;q=1, zh-Hans-CN;q=0.9")
        header.setdefault("Connection", "keep-alive")
        self.client.headers.update(header)

    def client_post(self, url: str, data):
        """POST 的入口"""
        n = self.retry
        while n:
            n -= 1
            try:
                json_ = self.client.post(url=url, data=data, headers={'Content-Length': str(len(data))})
                if json_.status_code == 200:
                    if self.debug_level >= 3:
                        logger.info(f'HTTP请求成功: {url}')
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

    @staticmethod
    def try_fragmentID(con_: dict):
        try:
            return con_['fragmentId']
        except:
            return None

    # 获取书籍列表 -
    def booksList(self):
        """获取书籍列表

        :return list -
        """
        url = self.api_bookList
        data = '{"bookReadStatus":-1,"order":1,"pageSize":1000,"page":1}'
        n = self.retry
        while n:
            n -= 1
            json_ = self.client.post(url=url, data=data, headers={'Content-Length': str(len(data))})
            if json_.status_code == 200:
                booksInfo = json.loads(json_.text)
                if booksInfo["totalCount"] == len(booksInfo["books"]):
                    if 'fragmentId' in booksInfo['books'][0]['contents'][1].keys():
                        with open(self.f_booksList, 'w', encoding='utf8') as f:
                            f.write(json.dumps(booksInfo["books"]))
                        if self.debug_level >= 3:
                            logger.info(f'获取书籍列表完成...共{len(booksInfo["books"])}本')
                        return booksInfo["books"]
                    else:
                        logger.error(f'获取的书籍列表中没有：fragmentId 字段，token过期可能！')
                        if self.strict_mode:
                            raise BooksListError("信息监测：fragmentId字段未找到！")
            else:
                logger.warning(f'URL:[{json_.status_code}]{url}异常返回！')
        if self.strict_mode:
            raise
        return 'Error'

    # 获取一本书的书籍的详细信息：
    def book_oneDetail(self, book: dict, token=None):
        """获取书籍的详细信息：

            主要是通过：contents.fragmentID 拉取详细信息
                contents[0] = {
                            "fragmentId": 200003794,
                            "mediaDuration": 0,
                            "memberOnly": true,
                            "type": 1  --
                            }
                type: 1 --> 书籍的页面信息
                type: 2 --> 音频  时间大于7 min
                type: 3 --> 视频  playlist.m3u8 大于700行

            得到的是JSON字符串：>> trial = False << 为全文
        :return: {bookID, bookName, fragmentID, CreateTime, LastUpdateTime, bookCoverURL, introduction, mp3URL, m3u8URL}
        """

        def get_info(data_):
            # print(data_)
            info = self.client.post(url=url, data=data_, headers={'Content-Length': str(len(data_))})
            if info.status_code == 200:
                bookInfo = json.loads(info.text)
                if bookInfo['success'] is True:
                    if bookInfo['trial'] is False:
                        return bookInfo
                    else:
                        logger.warning(f'获取到的是试用版数据检查Cookie；{data_}')
                        if self.strict_mode:
                            raise HTTPError(f'获取到的是试用版数据检查Cookie；{data_}')
                else:
                    logger.warning(f'获取书籍详情失败: {bookInfo["message"]}')
                    if self.strict_mode:
                        raise HTTPError(f'获取书籍详情失败: {bookInfo["message"]}: {data_}')

        if token is None:
            token = "20200103paGqXp12pzS11Z3NaTo"
        url = self.api_bookCount
        contents = book['contents']
        mp3URL, m3u8URL, bookContent, speechCount, lastUpdateTime = None, None, None, None, None
        for _content in contents:
            fragment_id = self.try_fragmentID(_content)
            if fragment_id is None:
                logger.warning(f'由于{book["title"]}:type{_content["type"]}的fragmentId没找到，所以跳过本次循环！')
                continue
            if _content['type'] == 1:
                pass
            elif _content['type'] == 2:
                data = f'{{"fragmentId":{fragment_id},"albumId":0,"token":"{token}","programId":0}}'
                data = get_info(data)
                mp3URL, bookContent, lastUpdateTime = data['mediaUrls'], data['content'], data['lastUpdateTime']
            elif _content['type'] == 3:
                data = f'{{"fragmentId":{fragment_id},"albumId":-8888888,"token":"{token}","programId":-8888888}}'
                data = get_info(data)
                m3u8URL, bookContent, lastUpdateTime = data['mediaUrls'], data['content'], data['lastUpdateTime']
            else:
                raise
        if None not in [mp3URL, m3u8URL]:
            logger.info(f'下载成功：')
        elif None in [bookContent, lastUpdateTime]:
            logger.error(f'数据获取失败: {book["title"]}')
        else:
            logger.warning(f'部分下载成功：{book["title"]}')
        return {'bookID': book['id'],
                'bookName': book['title'],
                'summary': book['summary'],
                'fragmentID': {'introduction': self.try_fragmentID(contents[0]),
                               'mp3': self.try_fragmentID(contents[1]),
                               'm3u8': self.try_fragmentID(contents[2]),
                               },
                'createTime': book['createTime'],
                'lastUpdateTime': lastUpdateTime,
                'coverURL': book['imageUrl'],
                'introduction': bookContent,  # type1
                'mp3URL': mp3URL,  # type2
                'm3u8URL': m3u8URL,  # type3
                }
        # {bookID, bookName, fragmentID, CreateTime, LastUpdateTime, bookCoverURL, introduction, mp3URL, m3u8URL}

    def book_anyDetail(self):
        """生成器函数：导出每一条的bookInfo"""
        bookList = json.loads(open(self.f_booksList, 'r', encoding='utf8').read())
        for _book in bookList:
            if _book['id'] in [_[0] for _ in self.__sql.select(self.table_name, 'bookID')]:
                logger.info(f'{_book["id"]}存在于数据库中...')
                continue
            logger.info(f'{_book["id"]}:{_book["title"]}开始更新...')
            yield self.book_oneDetail(_book, self.token)
            time.sleep(5)

    def save_bookInfo(self):
        """保存bookInfo信息。"""
        _ = self.book_anyDetail()  # 初始化生成器对象， 在for中自动调用next() 方法。
        try:
            for info in _:
                if info['lastUpdateTime'] is None:
                    continue
                for k in info.keys():
                    if not isinstance(info[k], str):
                        info[k] = json.dumps(info[k])
                self.__sql.insert(self.table_name, **info)
                logger.info(f'数据库写入成功：{info["bookName"]}')
        except:
            raise
        finally:
            logger.info('开始下载数据库保存到本地...')
            with open(self.f_bookInfoList, 'w', encoding='utf8') as f:
                f.write(json.dumps(self.__sql.select('Books', '*', result_type=dict), ensure_ascii=False))
            logger.info(f'所有数据已经全部写入本地json文件({self.f_bookInfoList})')

    def test_idRepeat(self):
        bookList = json.loads(open(self.f_booksList, 'r', encoding='utf8').read())
        allList = json.loads(open(r'.\sup\[Manual]bookList_noFragmentId.json', encoding='utf8').read())['books']
        bookIds = [x['id'] for x in bookList]
        _ = json.dumps([x for x in allList if x['id'] not in bookIds], ensure_ascii=False)
        with open('./sup/NoFragmentBooks.json', 'w', encoding='utf8') as f:
            f.write(_)


class FDKnowledge(FanDengReader):
    """

    POST https://api.dushu.io/KnowledgeSupermarket/AlbumList data='page=1&pageSize=10&categoryId=0&order=1'
    樊登读书 - 知识超市列表      - data page 页面数 pageSize 页面大小  categoryId {0: 全部, 1: 专辑, 2: 精品课程} order 排序

    POST https://api.dushu.io/Album/Info  data='token=&albumId=200019354'
    樊登读书 - 知识超市 节目信息列表
        有的可以直接获取到audioURL，有些获取不到。

    POST https://api.dushu.io/Program/Content data= 'albumId=200019360&programId=200001435&fragmentId=200003782'
    樊登读书 - 知识超市 - 某一课的详情页。  - 未购买还是无法获取到audioURL < 很有可能是Token的原因 -- Yes

    只要添加合适的Token就可以获取到全部的信息

    """

    api_knowledgeList = 'https://api.dushu.io/KnowledgeSupermarket/AlbumList'
    api_knowledgeCourseInfo = 'https://api.dushu.io/Album/Info'
    api_knowledgeCourseContent = 'https://api.dushu.io/Program/Content'

    def __init__(self, token=None):
        super().__init__(token=token)
        self.f_knowledgeList = './sup/knowledgeList.json'
        self.f_allKnowledgeInfo = './sup/allKnowledgeInfo.json'

    def know_get_albumList(self):
        """获取知识超市的课程列表

        数据结构：
        """
        _url = self.api_knowledgeList
        _data = 'page=1&pageSize=100&categoryId=0&order=1'
        _js = self.client_post(_url, data=_data)
        if _js is -1:
            raise BooksListError('初始化列表失败！')
        _knowledgeList = _js.json()
        if _knowledgeList.get('success') is True:
            with open(self.f_knowledgeList, 'w', encoding='utf8') as f:
                f.write(_js.text)

        print(_js)


if __name__ == '__main__':
    logger.addHandler(consle_handler)  #
    urllib3.disable_warnings()
    # from HTTP.Download_FanDengReader.header import header_bodyReader

    # know = FDKnowledge()
    # know.client_set_header(header_bodyReader)
    # know.know_get_albumList()

    # requests.adapters.DEFAULT_RETRIES = 15
    # 测试 函数
    # d = '{"fragmentId":200003797,"albumId":0,"token":20200103paGqXp12pzS11Z3NaTo,"programId":0}'
    a = FanDengReader()
    a.booksList()
    # a.f_booksList = r'C:\code\Py\HTTP\Download_FanDengReader\sup\NoFragmentBooks.json'
    # a.save_bookInfo()
    # print(a)
