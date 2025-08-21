#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : alist_sync.py
@Author     : LeeCQ
@Date-Time  : 2022/10/29 17:23
"""
import time
import typing
from pathlib import PurePosixPath as Path


class Operator:
    """操作器"""

    def create_path(self, path, item_value):
        """创建"""

    def update_path(self, path, item_value):
        """更新"""

    def update_status(self, path, status):
        """update_status"""

    def select_path(self, path) -> dict:
        """查找"""

    def delete_path(self):
        """删除"""


class UpdateCache(Operator):
    """缓存值验证器"""

    def items(self) -> typing.Iterable:
        """pass"""


class FileRecord(Operator):
    """File"""

    def __init__(self):
        self.sub_path = None

    """文件持久化"""


class AlistClient:
    """Alist"""

    def __init__(self, base_url):
        pass

    def login(self):
        """登录"""

    def set_token(self):
        """设置Token"""

    def fs_copy(self, a, b, c):
        """copy"""

    def fs_list(self, in_dir) -> list:
        """fs"""
        pass


def time_2_timestamp(_t: str) -> int:
    """时间戳转换"""
    return int(time.mktime(time.strptime(_t, '%Y-%m-%dT%H:%M:%SZ')))


class Sync:
    """同步主要逻辑"""

    def __init__(self, config):
        self.items = ['/test1', '/test2', '/test3']

        self.record_files = FileRecord()
        self.update_cache = UpdateCache()
        self.alist_client = AlistClient()

    """
    1. 已经登录成功 
    
    """

    def scan_update_file(self):
        """扫描更新的文件"""
        for item in self.items:
            self.scan_file_in_item(item)

    def scan_file_in_item(self, in_dir):
        """扫描更新文件"""
        for path in self.alist_client.fs_list(in_dir):
            if path.get('is_dir'):
                self.scan_file_in_item(Path(in_dir).joinpath(path.name).as_posix())
            else:
                old_p = self.record_files.select_path(path)
                op_time = old_p.get('update_time', 0) if old_p else 0
                self.update_cache.update_path(path, time_2_timestamp(path.time) - op_time)

    @staticmethod
    def get_dict_max_key(dic: dict):
        """Get Key from a dict"""
        max_val = max(dic.values())
        if max_val == 0:
            return None
        return list(dic.keys())[list(dic.values()).index(max_val)]

    def verify_copying(self, path):
        """验证正在进行copy

        :return Noting, Doing, Down
        """

    def copy_file(self, sor, target, file):
        """拷贝文件

        1. 验证目标文件是否存在  是 -> 2,   否 -> 3
        2. 移动目标到 /@alist_sync_older_file
                     产生2个文件： 1. 源文件(name_id)  2. name_id.json
             2.1 复制文件到 /@alist_sync_old_file/
             2.2 生成源文件信息 到 /@alist_sync_old_file/.json
             2.3 验证上述文件存在   -->  删除源文件
        3. 开始 fs_copy()   -- fs_copy 实际是在alist 上生成一个task, 进行异步的复制
        4. 调用 task/copy/undone 接口，检查是否已经添加 task
        5. 将 目标path update_time  设置为 upping
        """
        try:
            old_s = self.alist_client.fs_get(Path(target).joinpath(file))
            if old_s:
                self.alist_client.fs_copy()
                self.alist_client.create_file('md5.json')

        except Exception:
            """"""

    def sync_files(self):
        """update"""
        for path, up_cache in self.update_cache.items():
            update_item = self.get_dict_max_key(up_cache)
            for item in self.items:
                if item == update_item:
                    continue

                self.alist_client.fs_copy(Path(item).joinpath(path).parent, Path(item).joinpath(path).parent, Path(path).name)
                self.verify_copying()
