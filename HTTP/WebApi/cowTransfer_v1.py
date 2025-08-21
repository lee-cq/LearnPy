#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : v1_
@Author     : LeeCQ
@Date-Time  : 2020/2/8 17:12

获取牛奶快传的下载地址
"""
import inspect
import logging
import sys
import tempfile
import time

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级

import requests, urllib3
import json, os

THRESHOLD_FILE_SIZE = 4 * 1024 ** 2
file_type = {
    '.zip': 'application/x-zip-compressed',
    '.txt': 'text/plain',
    '.doc' and '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.exe': ' application/x-msdownload',

    'other': 'application/octet-stream'
}


def get_function_name():
    """获取正在运行函数(或方法)名称"""
    return inspect.stack()[1][3]


def header_2_dict(header: str):
    """把header字符串转化为dict"""
    headers, split_char = dict(), ': '
    for line in header.split('\n'):
        header = line.split(split_char)
        header_name = header.pop(0).strip()
        header_value = split_char.join(header).strip()
        if header_name and header_value:
            headers.setdefault(header_name, header_value)
    return headers


class CowError(Exception): pass


class HTTPError(CowError): pass


class FileNotFind(CowError): pass


class SendPrepareError(CowError): pass


class UploadBeforeError(CowError): pass


class UploadingError(CowError): pass


class CombineBigFileError(CowError): pass


class dict(dict):
    def up_one(self, k, v):
        """通过键值对参数向已有的列表中添加一个"""
        return self.update({k: v})

    def up_and_return(self, k):
        """更新字典并返回自己"""
        self.update(k)
        return self


class CowTransferDownLink:
    """

    分享地址：https://c-t.work/s/59f4ddd86d8843
    下载地址：https://static.cowtransfer.com/         域名
            69dcc95a-7b54-4514-8554-0bb87a23cdc5/   路径参数1
            59f4ddd8-6d88-43c5-a413-d38825335d46/   路径参数2
            MediaCreationTool1909.exe?              文件名
            onett=c4770f39caf7b3d76c003a093d09733c&  token
            attname=MediaCreationTool1909.exe        文件名

    单一文件：https://c-t.work/s/59f4ddd86d8843
        =================== 获取文件信息的JSON =================================
        GET https://cowtransfer.com/transfer/transferdetail?url=59f4ddd86d8843 HTTP/1.1
        Host: cowtransfer.com
        Connection: keep-alive
        Accept: application/json
        User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/78.0.3904.108 Safari/537.36
        Sec-Fetch-Site: same-origin
        Sec-Fetch-Mode: cors
        Referer: https://cowtransfer.com/s/59f4ddd86d8843
        Accept-Encoding: gzip, deflate, br
        Accept-Language: zh-CN,zh;q=0.9

        ================= 获取带onett参数的link ?guid=json.transferFileDtos.guid  =======================
        POST https://cowtransfer.com/transfer/download?guid=57138fa5-116e-44b1-8aeb-2e92bd80c3ae HTTP/1.1
        Host: cowtransfer.com
        Connection: keep-alive
        Content-Length: 0
        Accept: application/json
        Origin: https://cowtransfer.com
        User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/78.0.3904.108 Safari/537.36
        Sec-Fetch-Site: same-origin
        Sec-Fetch-Mode: cors
        Referer: https://cowtransfer.com/s/59f4ddd86d8843
        Accept-Encoding: gzip, deflate, br
        Accept-Language: zh-CN,zh;q=0.9



    文件夹：https://c-t.work/s/2fd25fbc934244

        ============== 获取JSON信息 =============================
        GET https://cowtransfer.com/transfer/transferdetail?url=59f4ddd86d8843 HTTP/1.1

        1. ZIP下载：
            ============== 获取ZIP下载链接 ?guid=json.guid ===========================
            GET https://cowtransfer.com/transfer/download?guid=2fd25fbc-9342-44d5-89b2-32d1c81abd93

            ZIP下载链接例示：https://static.cowtransfer.com/zip/cowtransfer-1581139743462.zip?onett=79b8991da77273af74d5c02df04b32d0&attname=cowtransfer-1581141331167.zip

        2. 文件下载例示：
            ============= 获取文件的下载链接 ?guid=json.transferFileDtos.[guid]
    """
    HEADER = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/78.0.3904.108 Safari/537.36',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'cors',
    }
    FILE_INFO_API = 'https://cowtransfer.com/transfer/transferdetail?url='
    DOWNLOAD_LINK = 'https://cowtransfer.com/transfer/download?guid='

    f_fileInfo = './sup/v1_filesInfo.json'

    def __init__(self, share_url: str, retry: int = 3, timeout: int = 20,
                 save_json=False
                 ):
        # 初始化的参数映射
        self.shareLink, self.shareId = share_url, share_url.split('/')[-1]
        self.retry, self.timeout = retry, timeout
        self.saveJson = save_json
        # 客户端构建
        self.httpClient = requests.Session()
        self.httpClient.headers = self.HEADER
        self.httpClient.verify = False
        urllib3.disable_warnings()
        # RUN
        self._shareLink_302()
        self.HEADER.setdefault('Referer', self.shareLink)

        self.filesInfo = self._get_shareFiles()
        self.downLink_host, self.downLink_onett = None, None
        self.everyFile_downLink = list()  # 文件的下载链接
        self._single_fileLinks()  # 更新上面的变量

        self.zip_downLink = self._zip_fileLink()  # 文件夹的zip下载链接

    @staticmethod
    def __deJson(s: str and bytes and bytearray) -> dict:
        if len(s) > 0:
            return json.loads(s)
        else:
            return {'err': -1}

    def __request(self, url, header: dict = None, data: str = None):
        """GET统一接口"""
        n, status_code, e = self.retry, -1, ''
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
                    return _res
                else:
                    pass  # waring
            except Exception as _e:
                # waring
                e = _e
                logger.warning(e)
        # ========== waring ================
        return str(status_code) + ': ' + str(e)

    def _request_get(self, url, header: dict = None):
        return self.__request(url, header)

    def _request_post(self, url, data: str = '', header: dict = None):
        if header is None: header = dict()
        header.setdefault('Content-Length', str(len(data)))
        return self.__request(url, data=data, header=header)

    def _shareLink_302(self):
        header = self.httpClient.head(self.shareLink).headers
        try:
            self.shareLink = header['Location']
        except KeyError:
            logger.warning('No 302')

    def _get_shareFiles(self) -> json:
        """获取信息分享文件的信息 - JSON"""
        info = self._request_get(self.FILE_INFO_API + self.shareId)
        if isinstance(info, str): raise HTTPError(f'文件的信息获取失败：{info}')
        if self.saveJson:
            with open(self.f_fileInfo, 'w', encoding='utf8') as f:
                f.write(info.text)
        return json.loads(info.text)

    def _get_downLink(self, guid) -> str:
        """获取文件的下载链接入口 - POST"""
        link = self._request_post(self.DOWNLOAD_LINK + guid)
        if isinstance(link, (int, str)): raise HTTPError(f'直链获取失败：{link}')
        link = self.__deJson(link.text).get('link')  # 直链 - str
        self.downLink_onett = link.split('?')[-1]
        self.downLink_host = link[:link.find('/', 10) + 1]
        return link

    def _single_fileLinks(self):
        """获取文件的下载链接 - """

        def yield_downLink():
            for info in self.filesInfo['transferFileDtos']:
                name, size, guid, downName = info['fileName'], info['sizeInByte'], info['guid'], info['downloadName']
                if not self.downLink_onett and not self.downLink_host:
                    downLink = self._get_downLink(guid)
                else:
                    downLink = self.downLink_host + downName + '?' + self.downLink_onett
                yield {'fileName': name,
                       'size': size,
                       'guid': guid,
                       'downName': info['downloadName'],
                       'downLink': downLink
                       }

        _ = yield_downLink()
        for link in _:
            self.everyFile_downLink.append(link)

    def _zip_fileLink(self):
        """获取dir的ZIP下载链接 - """
        dirName, downLink = None, None
        if len(self.filesInfo['transferFileDtos']) > 1:
            dirName = self.filesInfo['transferFileDtos'][0]['downloadName'].split('/')[-2]
            downLink = self._get_downLink(self.filesInfo['guid'])
        return {'dirName': dirName,
                'downLink': downLink
                }

    # 仅仅获取下载链接
    def get_fileLinks_only(self):
        return [_.get('downLink') for _ in self.everyFile_downLink]

    def get_fileLinks_all(self):
        return self.everyFile_downLink

    def get_zipLink(self):
        return self.zip_downLink


class Prepare:
    # upToken, shareUrl, prefix, qrcode, error, error_massage, transferGuid
    __slots__ = ['uniqueUrl', 'upToken', 'transferGuid', 'prefix',
                 'shareUrl', 'qrcode', 'error', 'error_massage'
                 ]


class UploadFiles:
    """上传文件或者文件夹.


    输出分享链接 -

    小文件上传 - 4194304


    多文件上传机制 -
        循环before, upload, uploaded

    大文件上传分块机制 -
        每一个块会返回一个"ctx"值，合并的时候按照顺序这个值的顺序合并。

    """
    URL_ROOT = 'https://cowtransfer.com/'
    # 预备上传->{upToken, shareUrl, prefix, qrcode, error, error_massage}
    URL_PREPARE = 'https://cowtransfer.com/transfer/preparesend'
    URL_BEFORE = 'https://cowtransfer.com/transfer/beforeupload'  # 上传前准备->{expireAt}
    URL_UPLOAD = 'https://upload.qiniup.com/'  # 上传小文件的地址
    URL_UPLOAD_BIG = 'https://upload.qiniup.com/mkblk/'  # + 字节数
    # URL_ = 'upload.qiniup.com/mkfile/总字节数/key/{base64(prefix+/+transferGuid+/+fileName)}/fname/{base64(fileName)}'
    URL_MKFILE = 'https://upload.qiniup.com/mkfile/'
    URL_SET_PASSWD = 'https://cowtransfer.com/transfer/v2/bindpasscode'
    URL_UPLOADED = 'https://cowtransfer.com/transfer/uploaded'
    URL_COMPLETE = 'https://cowtransfer.com/transfer/complete'

    F_PREPARE = 'prepare.json'
    F_BEFORE = 'before.json'
    F_UPLOAD = 'upload.json'
    F_UPLOAD_BIG = 'upload-big.json'
    F_UPLOADED = 'uploaded.json'
    F_COMPLETE = 'complete.json'
    # 有需要可以考虑使用数据库

    HEADER = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/78.0.3904.108 Safari/537.36',
        'Origin': 'https://cowtransfer.com',
        'Referer': 'https://cowtransfer.com',
        'Connection': 'keep-alive',
    }

    def __init__(self, local_path: str and list, *args, valid_days: int = 7, massage: str = '',
                 retry: int = 3, timeout: int = 30, temp_path: str = None
                 ):
        if temp_path:
            self.temp_path = os.path.abspath(temp_path)
        else:
            self.temp_path = os.path.join(tempfile.gettempdir(), 'cow-transfer')
        os.makedirs(self.temp_path, exist_ok=True)

        self.retry, self.timeout = retry, timeout
        self.validDays = valid_days
        self.massage = massage
        #
        self.up_file_error_list = []
        self.is_upload_complete = False
        self._share_url = None
        self.prepare, self.prepare_dict = Prepare(), dict()
        # 创建上传目录树
        self.uploadFileList, self.totalSize = self.local_init(local_path, *args)
        # client
        self.httpClient = requests.Session()
        self.httpClient.verify = False
        self.httpClient.headers = self.HEADER
        urllib3.disable_warnings()
        self._requests_get(self.URL_ROOT)

    @property
    def share_link(self):
        if self.is_upload_complete:
            return self._share_url

    def local_init(self, local_path: list and str, *args):
        """

        {uploadPath, localPath, fileSize,
        :param local_path:
        :param args:
        :return:
        """

        path_list, total_size = [], 0
        if isinstance(local_path, str):
            path_list.append(local_path)
        elif isinstance(local_path, (tuple, list)):
            path_list.extend(local_path)
        path_list.extend(args)

        errorList = [_ for _ in path_list if not os.path.isdir(_) and not os.path.isfile(_)]
        if len(errorList) != 0:
            raise FileNotFind(f'文件或文件夹不存在：{errorList}')

        path_list = [info for info in self.local_yield(path_list)]  # 构造文件上传列表
        total_size = sum([_['fileSize'] for _ in path_list])  # 计算上传总大小
        return path_list, total_size

    # 生成器
    def local_yield(self, path_list):
        """"""
        for path_input in path_list:
            if os.path.isdir(path_input):
                for file in self.local_yield_dir(path_input):  # 遍历文件树
                    yield self.local_get_file_info(path_input, file)
            elif os.path.isfile(path_input):
                yield self.local_get_file_info(path_input, path_input)

    # 生成本地文目录树
    @staticmethod
    def local_yield_dir(dir_path):
        for path, dirName, files in os.walk(dir_path):
            for fileName in files:
                yield os.path.join(path, fileName)

    @staticmethod
    def local_get_file_info(path_input, path_file):
        l_path_input = os.path.abspath(path_input).split(os.sep)
        l_path_input.pop()
        l_path_file = os.path.abspath(path_file).split(os.sep)
        for _ in l_path_input:
            l_path_file.pop(0)
        uploadPath = '/'.join(l_path_file)

        return {'localPath': os.path.abspath(path_file),
                'uploadPath': uploadPath,
                'fileName': os.path.split(path_file)[1],
                'fileSize': os.path.getsize(path_file),
                'type': os.path.splitext(path_file)[1]
                }

    def __request(self, url, header: dict and str = None,
                  data: str and bytes = None,
                  retry: int = None, **kwargs) -> str or requests.Response:
        """GET统一接口"""
        n, status_code, e = retry or self.retry, -1, ''
        if not header: header = dict()
        if isinstance(header, str): header = header_2_dict(header)
        if isinstance(data, str): data = data.encode('utf8')
        while n:
            n -= 1
            try:
                if data is not None:
                    _res = self.httpClient.post(url, data=data, headers=header, timeout=self.timeout,
                                                verify=False, **kwargs
                                                )
                else:
                    _res = self.httpClient.get(url, headers=header, timeout=self.timeout, verify=False, **kwargs)
                status_code = _res.status_code
                if _res.status_code == 200:
                    logger.debug(f'HTTP请求成功! {url}')
                    return _res
                else:
                    logger.debug(f'HTTP非200返回: {status_code}')  # waring
            except Exception as _e:
                logger.debug(f'HTTP请求的过程中出现了意外：{_e}')
                e = _e
            time.sleep(5)
        logger.warning(f'HTTP请求失败，{self.retry}次')
        return str(status_code) + ': ' + str(e)

    def _requests_post(self, url, headers: dict and str = None, data='', retry: int = None,
                       **kwargs) -> str or requests.Response:
        return self.__request(url, header=headers, data=data, retry=retry, **kwargs)

    def _requests_get(self, url, headers: dict and str = None, retry: int = None, **kwargs) -> str or requests.Response:
        return self.__request(url, header=headers, retry=retry, **kwargs)

    def save_json_file(self, name, data):
        with open(os.path.join(self.temp_path, name), 'w') as f:
            json.dump(data, f)

    def read_json_file(self, name) -> json:
        with open(os.path.join(self.temp_path, name), 'r') as f:
            return json.load(f)

    def clear_temp_files(self):
        try:
            for path, _, files in os.walk(self.temp_path, topdown=False):
                for f in files:
                    os.remove(os.path.join(path, f))
            os.removedirs(self.temp_path)
        except FileNotFoundError:
            pass

    # 预上传 - 获取{upToken, shareUrl, prefix, qrcode, error, error_massage, transferGuid}
    def upload_prepare(self):
        """预上传 -

        POST https://cowtransfer.com/transfer/preparesend HTTP/1.1
        Content-Type: multipart/form-data; boundary=----WebKitFormBoundary37tK43Hxhlu7uGHY
        **other header

        Content-Disposition: form-data; name="totalSize"   106496
        Content-Disposition: form-data; name="message"
        Content-Disposition: form-data; name="notifyEmail"
        Content-Disposition: form-data; name="validDays"    7
        Content-Disposition: form-data; name="saveToMyCloud"   false
        Content-Disposition: form-data; name="downloadTimes"   -1
        Content-Disposition: form-data; name="smsReceivers"
        Content-Disposition: form-data; name="enableShareToOthers"     false
        正常请求 0D 0A 异常的 0A 0A
        """
        url = self.URL_PREPARE
        header = {'Content-Type': 'multipart/form-data; boundary=----WebKitFormBoundary37tK43Hxhlu7uGHY',
                  'Sec-Fetch-Site': 'same-origin',
                  'Sec-Fetch-Mode': 'cors',
                  'Accept-Encoding': 'gzip, deflate, br',
                  'Accept-Language': 'zh-CN,zh;q=0.9',
                  }
        data = (f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="totalSize"\r\n'
                f'\r\n'
                f'{self.totalSize}\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="message"\r\n'
                f'\r\n'
                f'{self.massage}\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="notifyEmail"\r\n'
                f'\r\n'
                f'\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="validDays"\r\n'
                f'\r\n'
                f'{self.validDays}\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="saveToMyCloud"\r\n'
                f'\r\n'
                f'false\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="downloadTimes"\r\n'
                f'\r\n'
                f'-1\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="smsReceivers"\r\n'
                f'\r\n'
                f'\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY\r\n'
                f'Content-Disposition: form-data; name="enableShareToOthers"\r\n'
                f'\r\n'
                f'false\r\n'
                f'------WebKitFormBoundary37tK43Hxhlu7uGHY--\r\n')

        try:
            _res = self.read_json_file(self.F_PREPARE)
        except FileNotFoundError:
            _res = self._requests_post(url, header, data, allow_redirects=False)
            # 以 error = False 判断正常
            if isinstance(_res, str):
                raise HTTPError(f"在预上传的过程中HTTP请求失败：{_res}")
            self.prepare_dict = _res = json.loads(_res.text)  # 转化JSON
            if _res.get('error') is not False:
                raise SendPrepareError(f'预上传服务器返回错误：【{_res.get("error")}：{_res.get("error_massage")}】')
        logger.debug(_res)

        self.prepare.upToken = _res['uptoken']
        self.prepare.prefix = _res['prefix']
        self.prepare.transferGuid = _res['transferguid']
        self.prepare.uniqueUrl = self._share_url = _res['uniqueurl']
        self.prepare.qrcode = _res['qrcode']
        self.save_json_file(self.F_PREPARE, _res)  # 保存文件
        # 更新upload_key
        self.uploadFileList = [dict(_).up_and_return({'key': '/'.join((self.prepare.prefix,
                                                                       self.prepare.transferGuid,
                                                                       _['uploadPath']))
                                                      }
                                                     ) for _ in self.uploadFileList]
        return 0

    def upload_before(self, up_file):
        """上传文件前期准备 - 每个文件上传前都有

        POST https://cowtransfer.com/transfer/beforeupload HTTP/1.1
        Accept: application/json
        Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryaJAvhhKkumfWGD6d
        Sec-Fetch-Site: same-origin
        Sec-Fetch-Mode: cors

        Content-Disposition: form-data; name="type"
        Content-Disposition: form-data; name="fileId"
        Content-Disposition: form-data; name="fileName"    m3u8Info.db
        Content-Disposition: form-data; name="fileSize"    106496
        Content-Disposition: form-data; name="transferGuid"   1d884c47-c477-4cce-8acb-912f296e2a13
        Content-Disposition: form-data; name="storagePrefix"  anonymous
        """
        url = self.URL_BEFORE
        header = {
            'Accept': 'application/json',
            'Content-Type': 'multipart/form-data; boundary=----WebKitFormBoundaryaJAvhhKkumfWGD6d',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-Mode': 'cors',
        }
        data = (f'------WebKitFormBoundaryaJAvhhKkumfWGD6d\r\n'
                f'Content-Disposition: form-data; name="type"\r\n'
                f'\r\n'
                f'\r\n'
                f'------WebKitFormBoundaryaJAvhhKkumfWGD6d\r\n'
                f'Content-Disposition: form-data; name="fileId"\r\n'
                f'\r\n'
                f'\r\n'
                f'------WebKitFormBoundaryaJAvhhKkumfWGD6d\r\n'
                f'Content-Disposition: form-data; name="fileName"\r\n'
                f'\r\n'
                f'{up_file["uploadPath"]}\r\n'
                f'------WebKitFormBoundaryaJAvhhKkumfWGD6d\r\n'
                f'Content-Disposition: form-data; name="fileSize"\r\n'
                f'\r\n'
                f'{up_file["fileSize"]}\r\n'
                f'------WebKitFormBoundaryaJAvhhKkumfWGD6d\r\n'
                f'Content-Disposition: form-data; name="transferGuid"\r\n'
                f'\r\n'
                f'{self.prepare.transferGuid}\r\n'
                f'------WebKitFormBoundaryaJAvhhKkumfWGD6d\r\n'
                f'Content-Disposition: form-data; name="storagePrefix"\r\n'
                f'\r\n'
                f'{self.prepare.prefix}\r\n'
                f'------WebKitFormBoundaryaJAvhhKkumfWGD6d--\r\n'
                )
        _res = self._requests_post(url, header, data)
        if n:=json.loads(_res.text).get('expireAt'):
            logger.info(f'服务器已经准备好接收文件{up_file.get("fileName")}了， 有效期为：{int(n/24)} 天')
            return 0
        else:
            logger.warning(f'在beforeUpload中，服务器返回了错误')
            return 1

    def upload_file(self):
        """"""
        for up_file in self.uploadFileList:
            logger.debug(up_file)
            if self.upload_before(up_file) !=0:
                continue  # 上传准备出现了错误
            if up_file['fileSize'] >= THRESHOLD_FILE_SIZE:
                self.upload_file_big()
            else:
                self.upload_file_small(up_file)

    def upload_file_small(self, up_file):
        """上传小文件的api -

        POST https://upload.qiniup.com/ HTTP/1.1
        Host: upload.qiniup.com
        Connection: keep-alive
        Origin: https://cowtransfer.com
        Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryVl5hxfoov2id8mHj
        Accept: */*
        Referer: https://cowtransfer.com/
        Accept-Encoding: gzip, deflate, br
        Accept-Language: zh-CN,zh;q=0.9

        ------WebKitFormBoundaryVl5hxfoov2id8mHj
        Content-Disposition: form-data; name="file"; filename="m3u8Info.db"
        Content-Type: application/octet-stream

        <data>
        ------WebKitFormBoundaryVl5hxfoov2id8mHj
        Content-Disposition: form-data; name="token"

        rkrC3sADAVnBtSQ_YTQgxi-3TEVapbu6rxmtmg0v:yTTSrrhnphpm1HR1qECgXeszppw=:eyJzY29wZSI6ImNmdHJhbnNmZXIiLCJkZWFkbGluZSI6MTU4MTM1MjcxMH0=
        ------WebKitFormBoundaryVl5hxfoov2id8mHj
        Content-Disposition: form-data; name="key"

        anonymous/1d884c47-c477-4cce-8acb-912f296e2a13/m3u8Info.db
        ------WebKitFormBoundaryVl5hxfoov2id8mHj
        Content-Disposition: form-data; name="fname"

        m3u8Info.db
        ------WebKitFormBoundaryVl5hxfoov2id8mHj--

        """
        with open(up_file['localPath'], 'rb') as f:
            file_data = f.read()
        url = self.URL_UPLOAD
        header = header_2_dict(
            """
            Connection: keep-alive
            Accept: application/json
            Origin: https://cowtransfer.com
            Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryVl5hxfoov2id8mHj
            Sec-Fetch-Site: same-origin
            Sec-Fetch-Mode: cors
            Referer: https://cowtransfer.com/
            Accept-Encoding: gzip, deflate, br
            Accept-Language: zh-CN,zh;q=0.9
            """
        )
        data = (f'------WebKitFormBoundaryVl5hxfoov2id8mHj\r\n'
                f'Content-Disposition: form-data; name="file"; filename="{up_file["fileName"]}"\r\n'
                f'Content-Type: application/octet-stream\r\n'
                f'\r\n'
                f'{file_data}\r\n'
                f'------WebKitFormBoundaryVl5hxfoov2id8mHj\r\n'
                f'Content-Disposition: form-data; name="token"\r\n'
                f'\r\n'
                f'{self.prepare.upToken}\r\n'
                f'------WebKitFormBoundaryVl5hxfoov2id8mHj\r\n'
                f'Content-Disposition: form-data; name="key"\r\n'
                f'\r\n'
                f'{up_file["key"]}\r\n'
                f'------WebKitFormBoundaryVl5hxfoov2id8mHj\r\n'
                f'Content-Disposition: form-data; name="fname"\r\n'
                f'\r\n'
                f'{up_file["fileName"]}\r\n'
                f'------WebKitFormBoundaryVl5hxfoov2id8mHj--\r\n'
                )
        _res = self._requests_post(url=url, headers=header, data=data)
        if isinstance(_res, str):
            logger.error(f'上传文件时HTTP出错：{_res}, {up_file["key"]}')
            # raise HTTPError(f'上传文件时HTTP出错：{_res},\n{up_file["key"]}')
        _res = json.loads(_res.text)
        if _res.get('hash') is None:
            self.up_file_error_list.append(up_file)
            logger.error(f'服务器返回了意料之外的消息：{_res}')
            # 调试时注意错误
        else:
            self.upload_uploaded(up_file)

    def upload_file_big(self):
        """上传大文件
        """

    def upload_file_big_uploading(self):
        """将采用多线程"""

    def upload_file_big_mkfile(self):
        """大文件上传合并"""

    def upload_uploaded(self, up_file):
        """
        POST https://cowtransfer.com/transfer/beforeupload HTTP/1.1
        Host: cowtransfer.com
        Connection: keep-alive
        Content-Length: 722
        Accept: application/json
        Origin: https://cowtransfer.com
        User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)
        Chrome/78.0.3904.108 Safari/537.36
        Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryXIhM58tsAODJaoXy
        Sec-Fetch-Site: same-origin
        Sec-Fetch-Mode: cors
        Referer: https://cowtransfer.com/


        Content-Disposition: form-data; name="type"video/vnd.dlna.mpeg-tts
        Content-Disposition: form-data; name="fileId"
        Content-Disposition: form-data; name="fileName"论大战略/playlist-00035.ts
        Content-Disposition: form-data; name="fileSize"2834664
        Content-Disposition: form-data; name="transferGuid"32272e0d-c7e5-477b-9036-0051ad99e2b1
        Content-Disposition: form-data; name="storagePrefix"anonymous

        """
        url = self.URL_UPLOADED
        header = {'Origin': 'https://cowtransfer.com',
                  'Referer': 'https://cowtransfer.com/',
                  'Content-Type': 'multipart/form-data; boundary=----WebKitFormBoundaryeyDiXQ9N84nwYwVn',
                  }
        data = (f'------WebKitFormBoundaryeyDiXQ9N84nwYwVn\r\n'
                f'Content-Disposition: form-data; name="fileId"\r\n'
                f'\r\n'
                f'\r\n'
                f'------WebKitFormBoundaryeyDiXQ9N84nwYwVn\r\n'
                f'Content-Disposition: form-data; name="transferGuid"\r\n'
                f'\r\n'
                f'{self.prepare.transferGuid}\r\n'
                f'------WebKitFormBoundaryeyDiXQ9N84nwYwVn--\r\n'
                )
        _res = self._requests_post(url, headers=header, data=data)
        if json.loads(_res.text) is True:
            return 0
        else:
            self.up_file_error_list.append(up_file)

    def upload_complete(self):
        """
        Origin: https://cowtransfer.com
        User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)
        Chrome/78.0.3904.108 Safari/537.36
        Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryf0sq1D6Eqz1nvL7f
        Sec-Fetch-Site: same-origin
        Sec-Fetch-Mode: cors
        Referer: https://cowtransfer.com/
        Accept-Encoding: gzip, deflate, br
        Accept-Language: zh-CN,zh;q=0.9

        ------WebKitFormBoundaryf0sq1D6Eqz1nvL7f
        Content-Disposition: form-data; name="transferGuid"

        32272e0d-c7e5-477b-9036-0051ad99e2b1
        ------WebKitFormBoundaryf0sq1D6Eqz1nvL7f--

        """
        url = self.URL_COMPLETE
        header = {'Origin': 'https://cowtransfer.com',
                  'Referer': 'https://cowtransfer.com/',
                  'Content-Type': 'multipart/form-data; boundary=----WebKitFormBoundaryf0sq1D6Eqz1nvL7f',
                  }
        data = (f'------WebKitFormBoundaryf0sq1D6Eqz1nvL7f\r\n'
                f'Content-Disposition: form-data; name="transferGuid"\r\n'
                f'\r\n'
                f'{self.prepare.transferGuid}\r\n'
                f'------WebKitFormBoundaryf0sq1D6Eqz1nvL7f--\r\n'
                )
        _res = self._requests_post(url=url, headers=header, data=data)
        if isinstance(_res, str):
            logger.error(f'上传文件时HTTP出错：{_res}')
        if json.loads(_res.text)['complete'] is True:
            self.is_upload_complete = True
            self.clear_temp_files()
            return 0
        else:
            logger.error(f'上传失败：{_res}')

    def quit(self):
        self.clear_temp_files()

    def run(self):
        # 1 构建上传目录树在 init 中完成
        self.upload_prepare()  # 预上传 -- 得到一些数据
        self.upload_file()
        if not self.up_file_error_list:
            self.upload_complete()
            return self._share_url
        else:
            logger.warning(self.up_file_error_list)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # self.quit()
        if exc_type is not None:
            logger.error(f"{exc_type = !s}\n{exc_val = !s}{exc_tb = !s}")


if __name__ == '__main__':
    logger.addHandler(consle_handler)  # 添加控制台
    # dic = {
    #     "论大战略mp4": 'https://c-t.work/s/f57299c9cf604f',
    #     "论大战略m3u8": 'https://c-t.work/s/32272e0dc7e547'
    # }
    with UploadFiles(r'C:\Users\LCQ\Desktop\leecc', valid_days=7) as self:
        self.run()
