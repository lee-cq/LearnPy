#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : down.py
@Author     : LeeCQ
@Date-Time  : 2020/1/8 23:55

负责从站点下载元数据.

"""
import logging
import sys

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

sys.path.append('.')

try:
    from HTTP.Download_FanDengReader.FD_v1 import *
except:
    from root import *

import os, time, json
import requests, urllib3


class FDDown(FanDengReader):
    """下载樊登读书的内容

    文件结构：
        /m3u8/allBooks
        /mp3/allBooks
        /mindMap/allBooks  : 有些书没有这玩意儿
        /speechDraft/all   : 同上
        /introduction/all
    """
    header = {"User-Agent": "FanDengAndroid",
              "Accept-Encoding": "identity",
              "Connection": "Keep-Alive"
              }

    def __init__(self, retry=5, timeout=30, debug_level=3, strict_mode=True,
                 dir_root='./FDReader/', wait_time=10, chunk_size=102400
                 ):
        super().__init__(retry=retry, timeout=timeout, debug_level=debug_level, strict_mode=strict_mode)
        self.__sql = FDSQL()
        self.dir_root = dir_root
        self.wait_time = wait_time
        self.chunk_size = chunk_size
        #
        urllib3.disable_warnings()
        self.client_set_header({})  # 不要添加用户信息
        # self.client.adapters.update({'DEFAULT_RETRIES': retry})
        #
        self.f_unbroken = '_unbrokenSize.json'

    def http_get_stream(self, url_):
        """

        :param url_:
        :return:
        """
        n = self.retry
        header_ = {"User-Agent": "FanDengAndroid",
                   "Accept-Encoding": "identity",
                   "Connection": "Keep-Alive"
                   }
        while n:
            n -= 1
            try:
                urllib3.disable_warnings()
                _res = requests.get(url_, headers=header_, timeout=self.timeout, stream=True, verify=False)
                if _res.status_code == 200:
                    for _data in _res.iter_content(chunk_size=self.chunk_size):
                        yield _data
                else:
                    logger.warning(f'HTTP请求失败({_res.status_code})：{url_}')
            except:
                logger.error(f'HTTP请求错误({sys.exc_info()}): {url_}')
                raise
            time.sleep(20)
        logger.error(f'重试{self.retry}次后失败！')
        if self.strict_mode:
            raise HTTPError(f'重试{self.retry}次后失败！')
        return -1

    # 判断文件是否完整
    def _judge_dataIntegrity(self, file_: str, count: int) -> bool:
        """判断文件是否下载完全

        :param file_: 文件名
        :param count: 获取到的大小
        :return 完整是 TRUE
        """
        count = int(count)
        # print(count, '<=', read_length)
        read_length = self.get_file_size(file_)
        if not read_length == -1:
            if count <= read_length:
                if self.debug_level < 2:
                    logger.info(f'文件下载完全：{file_}')
                return True
            else:
                logger.warning(f'文件下载不完全！({read_length / count:.2f}%)')
                return False
        else:
            return True  # 不执行删除

    # 获取本地文件的大小
    @staticmethod
    def get_file_size(file_) -> int:
        if os.path.exists(file_):
            # =============================================
            # 有更好的替代方案：os.path.fileSize()
            # with open(file_, 'rb') as m:
            #     while True:
            #         _ = len(m.read(self.chunk_size))
            #         if not _:
            #             break
            #         read_length += _
            # =============================================
            return os.path.getsize(file_)
        else:
            return -1

    # 初始化下载内容 - 删除下载未完成的文件
    def down_init_dataIntegrity(self, root_dir, file_type):
        """初始化已下载内容：

        主要负责删除下载的不完整文件。
        """
        filePath = os.path.join(root_dir, self.f_unbroken)
        try:
            with open(filePath, 'r', encoding='utf8') as f:
                _js = json.load(f)
        except FileNotFoundError as e:
            logger.warning(e)
            return
        n, all_item = 0, len(_js)
        for item in _js:
            if self.debug_level < 3:
                print(f'\r已完成：{n} / {all_item} ...', end='')
                n += 1
            if item.get('isOK'): continue  # 检测过了就不检测了
            filePath = os.path.join(root_dir, f'{item["bookID"]}-{item["bookName"]}.{file_type}')
            unbrokenSize = item['unbrokenSize']
            try:
                if not self._judge_dataIntegrity(filePath, unbrokenSize):
                    os.remove(filePath)
                    logger.warning(f'已删除未下载完成的文件：{filePath}')
            except FileNotFoundError as e:
                logger.warning(e)
        print()

    def down_init(self, root_dir, file_type):
        self.down_init_dataIntegrity(root_dir, file_type)

    # 下载mp3
    def down_mp3(self) -> None:
        """下载mp3

        mp3 => 'idd': int, 'bookID': int, 'bookName': str, 'mp3URL': list -->json
        :return
        """
        logger.info('正在从数据库读取数据')
        try:
            mp3s_info = self.SQL_search('mp3URL')
        except:
            mp3s_info = self.JSON_search('mp3URL')
        mp3root = os.path.join(self.dir_root, 'mp3')
        logger.info(f'初始化...')
        os.makedirs(mp3root, exist_ok=True)
        self.down_init(mp3root, 'mp3')
        for item in mp3s_info:
            mp3_name = f'{item.get("bookID")}-{item.get("bookName")}.mp3'
            mp3_path = os.path.join(mp3root, mp3_name)
            mp3_url = json.loads(item.get('mp3URL'))[0]
            if os.path.exists(mp3_path):
                if self.debug_level >= 3:
                    logger.warning(f'文件已下载：{mp3_path}')
                continue
            # print(mp3_path, mp3_url)
            # continue
            # 下载文件 requests stream 模式生成器
            mp3_unbrokenLength = 0
            try:
                logger.info(f'准备下载: {mp3_name}:{mp3_url}')
                # main -
                mp3Data = requests.get(mp3_url, headers=self.header, verify=False, stream=True)
                if not mp3Data.status_code == 200:
                    raise HTTPError(f'MP3文件HTTPError：{item.get("bookID")}-{item.get("bookName")}')
                mp3_unbrokenLength = int(mp3Data.headers.get('Content-Length'))
                item['unbrokenSize'] = mp3_unbrokenLength
                # 添加数据长度
                self.JSON_append(os.path.join(mp3root, self.f_unbroken), data=item)  #
                with open(mp3_path, 'wb') as _mp3:
                    bitCount, totalCount = 0, 0
                    logger.info(f'({item["idd"]}/{len(mp3s_info)})正在下载：{mp3_name}')  #
                    for m in mp3Data.iter_content(self.chunk_size):
                        _mp3.write(m)  # 写文件
                        _mp3.flush()
                        # 数据统计
                        bitCount += 1
                        print(
                            f'\r* 已下载 {bitCount * self.chunk_size / 1024 ** 2:.3f}/'
                            f'{mp3_unbrokenLength / 1024 ** 2:.3f} MB',
                            end='', flush=True)
                        totalCount += len(m)
                    print('\r', end='')
                    logger.info(f'数据传输完成({totalCount / 1024 ** 2:.3f} MB)：{mp3_path}')
            except requests.RequestException as e:
                # 处理HTTP
                print()
                logger.error('HTTPError %s', e)
                # =================================================
                #   2020.1.12 注释下方代码，在验证文件完整性的时候删除
                # -------------------------------------------------
                # if os.path.exists(mp3_path):
                #     os.remove(mp3_path)
                #     logger.error(f'下载过程中出现错误，已删除文件：{mp3_path}')
                # =================================================
                if self.strict_mode:
                    raise HTTPError(e)
            except TypeError as e:
                print()
                logger.error(e)
                if self.strict_mode:
                    raise TypeError(e)
            finally:
                # 判断文件的完整性
                if self._judge_dataIntegrity(mp3_path, int(mp3_unbrokenLength)):
                    logger.info(f'下载成功。')
                else:
                    if self.strict_mode:
                        os.remove(mp3_path)
                    else:
                        os.rename(mp3_path, os.path.join(os.path.dirname(mp3_path), f'[incomplete]{mp3_name}'))
            logger.info(f'等待10s'.center(50, '='))
            time.sleep(10)

    def down_m3u8(self):
        pass

    def down_mindMap(self):
        pass

    def down_speechDraft(self):
        """演讲实录或者访谈实录"""
        pass

    def down_introduction(self):
        """导读.html"""
        pass

    def SQL_search(self, col):
        """从数据库查询"""
        return self.__sql.select(self.table_name, 'idd', 'bookID', 'bookName', col,
                                 result_type=dict
                                 )

    # 从本地json文件中检索
    def JSON_search(self, col):
        with open(self.f_bookInfoList, 'r', encoding='utf8') as f:
            js_ = json.load(f)
        return [{'idd': _['idd'],
                 'bookID': _['bookID'],
                 'bookName': _['bookName'],
                 col: _[col]
                 } for _ in js_]

    def test(self):
        # self._judge_dataIntegrity(r'F:\FDReader\mp3\200000086-孔子传.mp3', 10000)
        path = r'F:\GameDownload\塞尔达传说：荒野之息-安装后文件\SaiErDaChuanShuoHYZX.part01.rar'
        a = time.time()
        print(os.path.getsize(path), time.time() - a)
        a = time.time()
        print(self.get_file_size(path), time.time() - a)

    @staticmethod
    def JSON_append(file, data):
        _js = []
        _start = time.time()
        try:
            with open(file, 'r', encoding='utf8') as f:
                _js = json.load(f)
                idd, bookName, bookID = [], [], []
                [(idd.append(_.get('idd')), bookID.append(_.get('bookID')), bookName.append(_.get('bookName'))) for _ in
                 _js]
                if data.get('bookID') is not None and data.get('bookID') not in bookID:
                    _js.append(data)
        except FileNotFoundError as e:
            logger.warning(e)
            _js = [data, ]
        except InitiativeException:
            pass
        finally:
            with open(file, 'w', encoding='utf8') as f:
                json.dump(_js, f, ensure_ascii=False)
            logger.info(f'添加JSON时间：{time.time() - _start:.2f}s')


if __name__ == '__main__':
    urllib3.disable_warnings()
    logger.addHandler(consle_handler)  #
    _ = FDDown(dir_root=r'F:\FDReader', strict_mode=False, debug_level=2)
    # _.down_mp3()
    print(_.JSON_search('m3u8URL'))
    # _.test()
    # m3 = _.JSON_search('m3u8URL')
    # print(m3)
