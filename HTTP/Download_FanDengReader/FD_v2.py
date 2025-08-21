#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : FD2
@Author     : LeeCQ
@Date-Time  : 2020/1/27 22:27

v1:
    仅仅更新题录 - > 不下载源数据

v2:
    1. 比v1版本增加思维导图 和 演讲稿的功能 -- ok
    2. 修改表结构                       -- ok
    3. 完善注释                        -- ok

    v2 - 完成 2020/03/05   << 定稿 

"""

import logging
import re
import sys
import time

logger = logging.getLogger("FDReader")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

__all__ = ['FanDengReader', ]

import json
from pymysql.err import *

from sqllib import SQLiteAPI, sql_join
# from HTTP._common.request_class import header_2_dict, cookie_2_dict
from HTTP.Download_FanDengReader.common import Common, _user as _u, _passwd as _p
from HTTP.Download_FanDengReader.err import *


def is_json(_data: str) -> bool:
    """
    用于判断一个字符串是否符合Json格式
    :param _data:
    :return: Bool
    """
    if isinstance(_data, str):  # 首先判断变量是否为字符串
        try:
            json.loads(_data, encoding='utf-8')
        except ValueError:
            return False
        return True
    else:
        return False


class FanDengReader(Common):
    """更新樊登读书的书籍信息；并更新到数据库，

    self.booksList(self): --> 获取书籍的列表 -> 访问 POST https://api.dushu.io/books

    self.book_oneDetail(self, book: dict, token=None):
        --> 获取一本书籍的详细信息：目的 GET - (mp3Url, m3u8Url)
        --> 访问 POST https://api.dushu.io/fragment/content
            -> book - {title: Any, contents: [{fragmentIdDict}, ... ]}
            -> token - 会话token. <<< 需要配合cookie

    self.book_anyDetail(self):
        --> 生成器函数 << 遍历booksList

    self.save_bookInfo(self):
        --> 保存书籍信息到数据库

    """

    api_bookList = 'https://api.dushu.io/books'
    api_bookCount = 'https://api.dushu.io/fragment/content'

    f_booksList = './sup/booksList.json'
    f_bookInfoList = './sup/bookInfoList.json'

    def __init__(self, user: str = None, passwd: str = None,
                 header: dict = None, cookie: dict = None, token: str = None,
                 retry=5, timeout=30, debug_level=3, strict_mode=True,
                 dev=True
                 ):
        """初始化

        :param token:
        :param header:
        :param retry: 重试
        :param timeout:
        :param debug_level:
        :param strict_mode:
        :param token:
        :param dev:
        """

        super().__init__(header=header, cookie=cookie, token=token,
                         timeout=timeout, retry=retry, debug_level=debug_level,
                         strict_mode=strict_mode, dev=dev, user=user, passwd=passwd,

                         )
        self.table_name = 'Books_v2'
        self.table_name_new = 'Books_new'
        self.mysql.TABLE_PREFIX, self.sqlite.TABLE_PREFIX = 'FD_', 'FD_'

        self.create_table_FanDengReader()

    def create_table_FanDengReader(self):  # 下一个版本增加 - 思维导图(Url), 演讲实录的(Content)
        """创建数据表 - 分别在 mysql和sqlite中"""
        _c = (  # " `idd`              INT(4)    AUTO_INCREMENT , "  # 数据库排序
            " `bookId`           INT(5) UNIQUE NOT NULL  , "  # 1书籍的Id
            " `bookName`         VARCHAR(50)   NOT NULL  , "  # 2书籍名称
            " `summary`          VARCHAR(100)            , "  # 3简介
            " `fragmentIdDict`   JSON                   , "  # 4碎片Id
            " `createTime`       BIGINT                   , "  # 5创建时间
            " `lastUpdateTime`   BIGINT                   , "  # 6更新时间
            " `coverUrl`         VARCHAR(110)             , "  # 7封面
            " `introduction`     MEDIUMTEXT             , "  # 8介绍
            " `wordRecord`       MEDIUMTEXT           , "  # 9文字记录 [演讲实录，访谈实录]
            " `mindMapContent`   MEDIUMTEXT             , "
            " `mp3Url`           VARCHAR(110)           , "  # 10音频地址
            " `m3u8Url`          VARCHAR(110)           , "  # 11视频地址
            " `mindMapUrl`       VARCHAR(110)           , "  # 12思维导图
            " PRIMARY KEY ( idd, bookId )"  # 主键
        )
        _cl = (('`idd`', 'INT(4)', ' AUTO_INCREMENT', ''),)
        _cm, _cs = sql_join(_cl)
        _cm, _cs = ', '.join([_cm, _c]), ', '.join([_cs, _c])

        _a = "default charset=gb18030; "
        self.mysql.create_table(_cm, table_name=self.table_name, table_args=_a)
        self.sqlite.create_table(table_name=self.table_name, keys=_cs)
        self.sqlite.create_table(table_name=self.table_name_new, keys=_cs)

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
                            f.write(json.dumps(booksInfo["books"], ensure_ascii=False))
                        if self.debug_level >= 3:
                            logger.info(f'获取书籍列表完成...共{len(booksInfo["books"])}本')
                        return booksInfo["books"]
                    else:
                        logger.error(f'获取的书籍列表中没有：fragmentId 字段，token过期可能！')
                        if self.strict_mode:
                            raise BooksListError("信息监测：fragmentId字段未找到！")
            else:
                logger.warning(f'Url:[{json_.status_code}]{url}异常返回！')
        if self.strict_mode:
            raise
        return 'Error'

    def _parse_detail(self, _json: dict) -> dict:
        """解析

        解析 思维导图的 Url -
        解析 演讲实录的 content

        :param _json:
        :return: {mainMap, mainMapUrl, wordRecord, wordRecordUrl}
        """

        def fields(_j: dict):
            """返回fragmentId和transId"""
            try:
                return _j['fields']
            except Exception:
                return dict()

        def post(_jump) -> dict:
            """发送一个post请求, 如果失败，返回空的字典"""
            _f = fields(_jump).get('fragmentId')
            if _f is not None:
                try:
                    return self.get_info(
                        self.api_bookCount,
                        f'{{"fragmentId":{_f},"albumId":0,"token":"{self.token}","programId":0}}'
                    )
                except:
                    logger.warning(f'获取失败{_f}')
                    return dict()
            else:
                return dict()

        logger.debug('准备更新 演讲实录 和 思维导图')
        __dic, jumpList = dict(), _json.get('jumpList')
        if jumpList is None:
            return __dic
        for jump in jumpList:
            # logger.debug(jump.get('moduleName'))
            if jump.get('moduleName') == '思维导图':  # 解析
                _con = post(jump)
                mindMapUrl = re.compile(r'<img.*?src="(.*?)".*?>',
                                        re.S).findall(str(_con.get('content'))) or [fields(jump).get('resourceUrl'), ]
                __dic.update({'mindMap': fields(jump).get('fragmentId'),
                              'mindMapContent': _con.get('content'),
                              'mindMapUrl': mindMapUrl  # 转化列表，统一数据类型
                              }
                             )
                logger.debug(f'解析到思维导图：{fields(jump).get("fragmentId")}->{mindMapUrl}')
            if jump.get('moduleName') in ['演讲实录', '访谈实录', '对谈实录']:
                _con = post(jump)
                __dic.update({'wordRecord': fields(jump)['fragmentId'],
                              'wordRecordUrl': _con.get('content')
                              }
                             )
                logger.debug(f'解析到{jump.get("moduleName")}：{fields(jump)["fragmentId"]}')
        logger.debug(__dic)
        return __dic

    # 获取一本书的书籍的详细信息：
    def book_oneDetail(self, book: dict):
        """获取书籍的详细信息：

            主要是通过：contents.fragmentId 拉取详细信息
                contents[0] = {
                            "fragmentId": 200003794,
                            "mediaDuration": 0,
                            "memberOnly": true,
                            "type": 1  --
                            }
                type: 1 --> 书籍的页面信息
                type: 2 --> 音频  时间大于7 min
                type: 3 --> 视频  playlist.m3u8 大于700行

            得到的是JSON字符串：->> trial = False << 为全文
        :return: {bookId, bookName, fragmentId, CreateTime, LastUpdateTime, bookCoverUrl, introduction, mp3Url, m3u8Url}
        """

        token = self.token or "20200103paGqXp12pzS11Z3NaTo"
        url = self.api_bookCount
        contents = book['contents']
        mp3Url, m3u8Url, bookContent, speechCount, lastUpdateTime, other = None, None, None, None, None, dict()
        for _content in contents:
            fragment_id, data = _content.get('fragmentId'), None
            if fragment_id is None:
                logger.warning(f'由于{book["title"]}:type{_content["type"]}的fragmentId没找到，所以跳过本次循环！')
                continue
            if _content['type'] == 1:
                pass
            elif _content['type'] == 2:  # get mp3Url
                data = f'{{"fragmentId":{fragment_id},"albumId":0,"token":"{token}","programId":0}}'
                data = self.get_info(url, data)
                mp3Url, bookContent, lastUpdateTime = data['mediaUrls'], data['articleContent'], data['lastUpdateTime']
            elif _content['type'] == 3:  # get m3u8Url
                data = f'{{"fragmentId":{fragment_id},"albumId":-8888888,"token":"{token}","programId":-8888888}}'
                data = self.get_info(url, data)
                m3u8Url, bookContent, lastUpdateTime = data['mediaUrls'], data['articleContent'], data['lastUpdateTime']

                other = self._parse_detail(data)
            else:  # get 思维导图  演讲实录
                pass

        if None not in [mp3Url, m3u8Url]:
            logger.info(f'下载成功：')
        elif None in [bookContent, lastUpdateTime]:
            logger.error(f'数据获取失败: {book["title"]}')
        else:
            logger.warning(f'部分下载成功：{book["title"]}')
        return {'bookId': book['id'],
                'bookName': book['title'],
                'summary': book['summary'],
                'fragmentIdDict': {'introduction': contents[0].get('fragmentId'),
                                   'mp3': contents[1].get('fragmentId'),
                                   'm3u8': contents[2].get('fragmentId'),
                                   'mindMap': other.get('mindMap'),  # 可能还有 transId, 如何保证兼容性
                                   'wordRecord': other.get('wordRecord'),
                                   },
                'createTime': book['createTime'],
                'lastUpdateTime': lastUpdateTime,
                'coverUrl': book['imageUrl'],
                'introduction': bookContent,  # type1
                'wordRecord': other.get('wordRecordUrl'),
                'mindMapContent': other.get('mindMapContent'),
                'mp3Url': mp3Url[0] if isinstance(mp3Url, (list, tuple)) else mp3Url,  # type2
                'm3u8Url': m3u8Url[0] if isinstance(m3u8Url, (list, tuple)) else m3u8Url,  # type3
                'mindMapUrl': other.get('mindMapUrl')[0] if isinstance(other.get('mindMapUrl'), list
                                                                       ) else other.get('mindMapUrl')
                }
        # {bookId, bookName, fragmentId, CreateTime, LastUpdateTime, bookCoverUrl, introduction, mp3Url, m3u8Url}

    def book_anyDetail(self):
        """生成器函数：导出每一条的bookInfo"""
        bookList = self.booksList()
        for _book in bookList:
            _book: dict
            if _book.get('id') in [_[0] for _ in self.sqlite.select(self.table_name, 'bookId')]:
                logger.info(f'{_book["id"]}存在于数据库中...')
                continue
            logger.info(f'{_book["id"]}:《{_book["title"]}》开始更新...')
            yield self.book_oneDetail(_book)
            time.sleep(self.wait_time)

    def save_bookInfo(self):
        """保存bookInfo信息 - 到 MySQL数据库。"""
        # self.create_table_FanDengReader()
        try:
            for info in self.book_anyDetail():  # 初始化生成器对象， 在for中自动调用next() 方法。
                if info['lastUpdateTime'] is None:
                    continue
                for k in info.keys():  # 多非字符串数据打包成str
                    if not isinstance(info[k], str):
                        info[k] = json.dumps(info.get(k))
                self.sqlite.insert(self.table_name, **info)
                self.sqlite.insert(self.table_name_new, **info)
                logger.info(f'数据库写入成功：{info["bookName"]}')
        except:
            raise
        finally:
            try:
                self.saveBookInfo_local2Tencent()
            except Exception as e:
                logger.error(f'上传到数据库出现错误：{e}')

    def saveBookInfo_combineSqlite(self):
        """合并SQLite"""

        return [self.sqlite.insert(table_name=self.table_name,
                                   ignore_repeat=True,
                                   **_
                                   ) for _ in self.sqlite.select(self.table_name_new, '*', result_type=dict)]

    def saveBookInfo_local2Tencent(self):
        """把本地数据库的内容批量上传到腾讯云数据库"""

        def pop(_l: list, index: int = 0):
            """移除指定游标内容，并返回自己"""
            _l = list(_l)
            _l.pop(index)
            return tuple(_l)

        keys = self.sqlite.show_columns(self.table_name)
        keys.remove('idd')
        values = self.sqlite.select(self.table_name_new, '*')
        if len(values) == 0: return 1
        values = [pop(_, 0) for _ in values]
        _s1 = time.time()
        cmd = (f' INSERT IGNORE INTO `{self.mysql.TABLE_PREFIX}{self.table_name}`  '
               f' ({", ".join([f" `{k}` " for k in keys])}) '
               f' VALUES ({", ".join([" %s " for _k in keys])})')
        logger.debug(f'数量：{len(keys)} {len(values[0])}  {cmd}')
        _a = self.mysql.write_rows(cmd, values)
        # self.mysql.insert()
        if _a >= 0:
            logger.info(f'成功向数据库更新 {_a} 条数据！上传时间时间：{time.time() - _s1:.2f}')
        else:
            logger.warning(f'向MySQL数据库更新数据失败，上传用时：{time.time() - _s1:.2f}')

    def saveBookInfo_dev2formal(self):
        """把测试环境的表复制到正式的环境"""
        _f = SQLiteAPI(self.f_sqlite)
        [_f.insert(self.table_name, ignore_repeat=True, **_)
         for _ in SQLiteAPI(self.f_t_sqlite).select(self.table_name, '*', result_type=dict)]

    def saveBookInfo_mysql2json(self):
        """把数据库的内容下载到本地，并保存为JSON文件"""
        logger.info('开始下载数据库保存到本地...')

        try:
            _s1, db = time.time(), self.mysql.select('Books', '*', result_type=dict)
            logger.debug(f'数据库下载完成, 准备写入本地, 用时: {time.time() - _s1:.2f}s')
        except OperationalError as e:
            logger.error(f'数据库操作错误：{e}')
            return -1
        _s2 = time.time()
        with open(self.f_bookInfoList, 'w', encoding='utf8') as f:
            f.write(json.dumps(db, ensure_ascii=False))
        logger.debug(f'JSON文件写入成功, 用时{time.time() - _s2:.2f}s')

        _db_s = time.time()
        [self.sqlite.insert(self.table_name, ignore_repeat=True, **_) for _ in db]
        logger.debug(f'写数据库用时：{time.time() - _db_s:.2f}s')

        logger.info(f'所有数据已经全部写入本地json文件({self.f_bookInfoList})和SQLite数据库({self.f_sqlite})')

    def run(self):
        """运行主体"""
        return self.save_bookInfo()

    def test_idRepeat(self):
        """测试 - 模块的可用性"""
        bookList = json.loads(open(self.f_booksList, 'r', encoding='utf8').read())
        allList = json.loads(open(r'.\sup\[Manual]bookList_noFragmentId.json', encoding='utf8').read())['books']
        bookIds = [x['id'] for x in bookList]
        _ = json.dumps([x for x in allList if x['id'] not in bookIds], ensure_ascii=False)
        with open('./sup/NoFragmentBooks.json', 'w', encoding='utf8') as f:
            f.write(_)


if __name__ == '__main__':
    logger.addHandler(consle_handler)  #

    a = FanDengReader(dev=False, strict_mode=True,
                      user=_u, passwd=_p
                      )
    # a.login('+77075068819', 'e12345')
    a.save_bookInfo()
    # a.saveBookInfo_dev2formal()
    a.saveBookInfo_local2Tencent()
    # a.saveBookInfo_mysql2json()
    # a.f_booksList = r'C:\code\Py\HTTP\Download_FanDengReader\sup\NoFragmentBooks.json'
    # a.save_bookInfo()
    # print(a)。
