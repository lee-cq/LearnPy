#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : ZhiXing
@Author     : LeeCQ
@Date-Time  : 2020/2/28 19:44

v1  -
    1. 完成购买          --  ok
    2. 完成数据导出       --  ok
    3. 设计表结构         --  ok

"""
import json
import logging
import sys
import time

logger = logging.getLogger("FDReader")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

from sqllib.SQLCommon import sql_join
# from HTTP._common import header_2_dict, cookie_2_dict
from HTTP.Download_FanDengReader.common import Common
from HTTP.Download_FanDengReader.err import *


class FDKnowledge(Common):
    """知识超市 - 现 智行学院获取

    POST https://api.dushu.io/KnowledgeSupermarket/AlbumList data='page=1&pageSize=10&categoryId=0&order=1'
    樊登读书 - 知识超市列表      - data page 页面数 pageSize 页面大小  categoryId {0: 全部, 1: 专辑, 2: 精品课程} order 排序

    POST https://api.dushu.io/Album/Info  data='token=&albumId=200019354'
    樊登读书 - 知识超市 节目信息列表
        有的可以直接获取到audioURL，有些获取不到。

    POST https://api.dushu.io/Program/Content data= 'albumId=200019360&programId=200001435&fragmentId=200003782'
    樊登读书 - 知识超市 - 某一课的详情页。  - 未购买还是无法获取到audioURL < 很有可能是Token的原因 -- Yes

    POST https://gateway-api.dushu.io/order-orchestration/orderWeb/appOrder/v100/create
         data = {"productType":3,"productInfoMap":{"count":0,"productId":--},"appId":"2002","orderType":6,"token": -- }
    樊登读书 - 知识超时 - 购买api

    只要添加合适的Token就可以获取到全部的信息

    目标：
        1. 采集全部音频数据
        2. 采集全部课程数据

    流程：One
        1. 登录
        2. 获取课程列表
        3. 循环课程列表
            3.1 获取课程详情 -
            3.2 判断是否购买 - No -> 购买  - < - 循环
            3.3 写入课程的信息到数据库
            3.4 循环课程内页
                3.4.1 获取课程内页
                3.4.2 判断是否时为 - 实验 - Yes -> 报错 或者 返回
                3.4.3 写数据库
                3.4.4 验证数据的完整性 - >
                3.4.5 完成

    流程：Two
        1. 登录
        2. 获取课程列表
        3. 循环课程列表
            3.0 判断数据库是否存在
            3.1 获取课程详情 -
            3.2 判断是否购买 - No -> 购买  - < - 循环
            3.3 写入课程的信息到数据库
            3.4 判断数据的完整性
        4. 从数据库读取数据 -- -> ProgramList <-
        5. 遍历列表 ProgramList - > 得到ProgramInfo < - Item
            5.1 遍历列表 ProgramInfo --> 得到Id等数据
                5.1.0 判断数据库中书否有相关的表 - Yes - > 跳过循环
                5.1.1 获取课程的内页
                5.1.2 判断是否时为 - 实验 - Yes -> 报错 或者 返回
                5.2.3 写数据库
                5.2.4 验证数据的完整性
                5.2.5 完成


    """
    f_knowledgeList = './sup/knowledgeList.json'
    f_allKnowledgeInfo = './sup/allKnowledgeInfo.json'

    api_knowledge_list = 'https://gateway-api.dushu.io/resource-orchestration-system/knowledge/v100/getMarketInfoByType'
    api_knowledge_albumInfo = 'https://api.dushu.io/Album/Info'
    api_knowledge_programContent = 'https://api.dushu.io/Program/Content'
    api_knowledge_buy = 'https://gateway-api.dushu.io/order-orchestration/orderWeb/appOrder/v100/create'

    no_buy_list = [200019365, 200019366]

    def __init__(self, user: str = None, passwd: str = None, header: dict = None, cookie: dict = None,
                 token: str = None, need_buy=True, dev=True, strict_mode=True,
                 retry=5, timeout=30, debug_level=3,
                 ):
        super().__init__(header=header, cookie=cookie, token=token,
                         retry=retry, timeout=timeout, debug_level=debug_level,
                         strict_mode=strict_mode, dev=dev,
                         user=user, passwd=passwd
                         )

        self.need_buy = need_buy
        self.table_name = 'Albums'
        self.table_bought = 'Bought'
        self.mysql.TABLE_PREFIX, self.sqlite.TABLE_PREFIX = 'ZX_', 'ZX_'
        self.albums_list = []
        self.create_table_albums()

    def create_table_bought(self):
        """创建数据表 - 购买者的信息"""
        _c = (('No', ' ', 'INT(4)  AUTO_INCREMENT', 'INTEGER PRIMARY KEY AUTOINCREMENT'),
              ('orderId', 'BIGINT UNIQUE NOT NULL'),
              ('orderNumber', 'BIGINT UNIQUE'),
              ('user', 'VARCHAR(20)'),
              ('passwd', 'VARCHAR(36)'),
              ('albumId', 'INT(5)'),
              ('albumName', 'VARCHAR(50)'),
              ('officePrice', 'FLOAT'),
              ('', '', 'PRIMARY KEY (No, orderId)')
              )
        _m, _s = sql_join(_c)
        _a = "default charset=gb18030; "
        logger.debug(_m)
        self.mysql.create_table(_m, table_name=self.table_bought, table_args=_a)
        self.sqlite.create_table(_s, table_name=self.table_bought)

    def create_table_albums(self):
        """创建数据表 - 储存课程的目录"""
        _c = (('', '', 'idd INT(4) AUTO_INCREMENT', ''),  # IDD 整数类型，限制MySQL
              ('albumId', 'INT(5) UNIQUE NOT NULL', '', ''),  # 课程的ID， 整数 -唯一
              ('albumName', 'VARCHAR(50) NOT NULL'),  # 课程名  最多50字符
              ('albumImage', 'BLOB'),
              ('price', 'FLOAT'),
              ('vipPrice', 'FLOAT'),
              ('author', 'VARCHAR(10)'),  # 作者 10字符
              ('authorIntro', 'TEXT'),  # 作者介绍 文本对象
              ('authorImage', 'MEDIUMBLOB'),  # 作者图片 - 字节对象
              ('albumIntro', 'MEDIUMTEXT'),  # 课程介绍 - 文本对象
              ('suitedPeople', 'VARCHAR(500)'),
              ('imageText', 'MEDIUMTEXT'),
              ('programList', 'JSON'),
              ('recommendAlbumList', 'JSON'),
              ('PRIMARY KEY', '', '(idd, albumId)', '(albumId)')
              )

        _m, _s = sql_join(_c)
        _a = "default charset=gb18030; "
        logger.debug(f'创建MySQL 表{self.table_name}：{_m}')
        logger.debug(f'创建SQLite表{self.table_name}：{_s}')
        self.mysql.create_table(table_name=self.table_name, keys=_m, table_args=_a)
        self.sqlite.create_table(table_name=self.table_name, keys=_s)

    def create_table_other(self, table_name):
        """创建表储存 课程的详细信息

        :param table_name:
        """
        _c = (('', '', 'idd INT(4) AUTO_INCREMENT', ''),
              ('albumId', 'INT(5) '),
              ('albumName', 'VARCHAR(50) NOT NULL'),
              ('fragmentId', 'INT(5) UNIQUE'),
              ('programId', 'INT(5)'),
              ('title', 'VARCHAR(100)'),
              ('updateTime', 'BIGINT'),
              ('content', 'MEDIUMTEXT'),
              ('mp3Url', 'VARCHAR(120)'),
              ('duration', 'FLOAT'),
              ('PRIMARY KEY', '', '( idd, fragmentId, programId )', '(fragmentId, programId)')
              )
        _m, _s = sql_join(_c)
        _a = "default charset=gb18030; "
        logger.debug(f'创建MySQL 表{table_name}：{_m}')
        logger.debug(f'创建SQLite表{table_name}：{_s}')
        self.mysql.create_table(table_name=table_name, keys=_m, table_args=_a)
        self.sqlite.create_table(table_name=table_name, keys=_s)

    def get_album_list(self):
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
            with open(self.f_knowledgeList, 'w', encoding='utf8') as f:
                f.write(_js.text)

        self.albums_list = _knowledgeList['data']
        return _knowledgeList['data']

    def for_get_album_info(self):
        """遍历课程列表，并写数据库"""
        _already = [_[0] for _ in self.sqlite.select(self.table_name, 'albumId')]
        logger.debug(_already)
        for album in self.get_album_list():
            if int(album['id']) in _already:
                logger.info(f'课程 "{album["title"]}"已经写入过了，无需再次写入 ... ')
                continue

            _album_info = self.get_a_album_info(album['id'])  # 取得内容
            if _album_info == -9999: continue  # 训练营
            logger.debug(f'INSERT SQL ALBUM INFO: {_album_info}')
            if _album_info['albumId'] is None and _album_info['albumName'] is None:
                logger.warning(f'《{album["id"]}:{album["title"]}》获取失败')
                continue

            _album_info = self.dict_2_json(_album_info)  # JSON格式转换
            self.sqlite.insert(self.table_name, ignore_repeat=True, **_album_info)  # 插入数据库
            logger.info(f'成功写入 - {_album_info.get("albumName")}')
            time.sleep(5)

    def get_a_album_info(self, album_id: (int, str)):
        """获取课程主体的详细信息"""
        _data = {"albumId": album_id, "token": self.token}
        _res = self.get_info(self.api_knowledge_albumInfo, json=_data)
        if len(_res) == 0 and self.need_buy:
            if self.buy_knowledge(album_id) == -9999:  # 购买课程
                return -9999
            time.sleep(5)
            return self.get_a_album_info(album_id)  # 递归调用自己重新获取

        logger.debug(f'ALBUM INFO: {_res}')
        _ = _res.get('purchaseImage')
        logger.debug(f'purchaseImage: {_}')

        return {'albumId': _res.get('id'),
                'albumName': _res.get('title'),
                'albumImage': self.client.get(_).content if _ is not None else None,
                'price': _res.get('price'),
                'vipPrice': _res.get('vipDiscountPrice'),
                'author': _res.get('author'),
                'authorIntro': _res.get('authorIntro'),
                'authorImage': None,
                'albumIntro': _res.get('intro'),
                'suitedPeople': _res.get('suitedPeople'),
                'imageText': _res.get('imageText'),
                'programList': _res.get('programList'),
                'recommendAlbumList': _res.get('recommendAlbums')
                }

    def for_get_program_info(self, album_id: (int, str)):
        """获取每一节课的详细信息"""
        self.create_table_other(str(album_id))  # 创建数据库
        _already = [_[0] for _ in self.sqlite.select(str(album_id), 'fragmentId')]
        logger.debug(f'FRAGMENT ID: {_already}')

        for program in json.loads(
                self.sqlite.select(self.table_name, 'programList', where=f'albumId = {album_id}')[0][0]):
            fragment_id, program_id = program.get('fragmentId'), program.get('id')

            if int(fragment_id) in _already: continue

            _res = self.get_a_program_info(album_id=album_id, fragment_id=fragment_id, program_id=program_id)  # 获取数据
            self.sqlite.insert(str(album_id), **_res)  # 插入数据库
            logger.info(f'{_res["albumName"]} -> {_res["title"]} -- 写入成功')
            time.sleep(0.5)
        # 上传到MySQL数据库

    def get_a_program_info(self, album_id: (int, str), fragment_id: (int, str), program_id: (int, str)):
        """获取一课的详细信息"""
        _data = {"fragmentId": fragment_id, "albumId": album_id, "token": self.token, "programId": program_id}
        _res = self.get_info(self.api_knowledge_programContent, json=_data)

        return {'albumId': _res.get('albumId'),
                'albumName': _res.get('albumName'),
                'fragmentId': _res.get('fragmentId'),
                'programId': _res.get('programId'),
                'title': _res.get('title'),
                'updateTime': _res.get('programPublishTime'),
                'content': _res.get('content'),
                'mp3Url': _res.get('mediaUrls')[0],
                'duration': _res.get('duration'),
                }

    def buy_knowledge(self, album_id: (int, str)):
        """购买Knowledge课程

        {"productType":3,"productInfoMap":{"count":0,"productId":200019356},
            "appId":"2002","orderType":6,"token":"token"}

        :param album_id:
        :return:
        """
        if int(album_id) in self.no_buy_list:
            logger.warning('训练营课程无法购买！')
            return -9999

        data = {"productType": 3, "productInfoMap": {"count": 0, "productId": album_id},
                "appId": "2002", "orderType": 6, "token": self.token}
        _res = self.client_post(self.api_knowledge_buy, json=data)
        if isinstance(_res, (str, int)):
            logger.error(f'HTTP错误：{_res}')
            return _res

        _res = _res.json()
        if data := _res.get('data'):
            logger.info(f'购买成功！{data.get("orderId")=}, {data.get("orderNumber")=}')
        else:
            logger.error(f'{_res.get("msg")}')

    def run(self):
        """整体的运行函数"""
        self.for_get_album_info()
        # _already_tables = self.sqlite.show_tables()
        for _ in [_[0] for _ in self.sqlite.select(self.table_name, 'albumId', )]:
            # if self.sqlite.TABLE_PREFIX + str(_) in _already_tables: continue
            self.for_get_program_info(_)


if __name__ == '__main__':
    logger.addHandler(consle_handler)  # 添加控制台

    a = FDKnowledge(dev=False, strict_mode=False,
                    user='+77075068819', passwd='e12345'
                    )
    print(a.sqlite.TABLE_PREFIX, a.mysql.TABLE_PREFIX)
    a.run()

