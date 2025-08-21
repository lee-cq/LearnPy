#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : ping分析.py
@Author     : LeeCQ
@Date-Time  : 2020/7/17 13:20

分析Ping结果:  -- ok
    1. 掉线率
    2. 一小时中平均每次掉线时长
    3. 最长掉线时长
    4. 掉线次数
    5. 平均延时
输出到文件   -- ok
"""
import re, os


class PingParse:
    """Ping信息解析, """
    IGNORE_LINE = ['Ping', ]

    def __init__(self, file_name, encoding="utf8", allow_time=1000, ):
        self.file_name = file_name
        self.encoding = encoding
        self.allow_time = allow_time
        self.datetime = None
        self.host = None
        self.ping = []
        self.parse_file()
        self.pingMax = self.max()
        self.pingMin = self.min()
        self.pingAve = self.average()
        self.offlineMax, self.offlineContinuous, self.OfflineAllTimes, self.offlineList = self.max_time_off()
        self.output()

    def output(self):
        """美化输出"""
        _s = (f'分析 {self.file_name} 中的Ping结果：\n'
              f'共 {len(self.ping)} 条数据；超时 {self.offlineContinuous}次 （{self.offlineContinuous/len(self.ping)*100:.2f}%）'
              f'单次超时连续超时: {max(self.offlineList)}s '
              f'\n'
              f'其中最大延迟 {self.pingMax}ms 最小延迟 {self.pingMin}ms 平均延迟 {self.pingAve:.2f}ms')
        print(_s)

    def open_file(self):
        """读取文档"""
        with open(self.file_name, 'r', encoding=self.encoding) as f:
            return f.read()

    def is_ignore_line(self, line):
        """判断是否忽略该行"""
        if len(line) <= 2:
            return True
        for _ig in self.IGNORE_LINE:
            if _ig in line:
                return True
        return False

    def parse_file(self):
        """打开文档"""
        for i in self.open_file().split('\n'):
            if self.is_ignore_line(i):
                continue
            if i.startswith("2020"):
                self.datetime, self.host = i.split(', ')
            elif i.startswith("来自"):
                self.ping.append(int(re.findall('时间=([0-9]*?)ms', i)[0]))
            elif i.endswith("统计信息:"):
                break
            else:
                self.ping.append("TimeOut")

    def max(self):
        """最大值"""
        return max([i if isinstance(i, int) else 0 for i in self.ping])

    def min(self):
        """最小值"""
        return min([i if isinstance(i, int) else 1001 for i in self.ping])

    def average(self):
        """平均值"""
        return sum([i if isinstance(i, int) else 1001 for i in self.ping]) / len(self.ping)

    def max_time_off(self):
        """计算最长时间, 连续掉线次数"""
        # def_flog = lambda a: 0 if a == 1 else 1
        _ping = [1 if isinstance(i, int) and i < self.allow_time else 0 for i in self.ping]
        # print(self.ping)
        _a, _flog = [], 1
        _last = _ping.pop(0)
        if _last == 0:
            _a_times = 1
            _flog = 0
        _a_times = 1 if _last == 0 else 0

        for i in _ping:
            if _flog == 0 and i == 1:  # 出断线
                _flog = 1
                _a.append(_a_times)
                _a_times = 0
            elif _flog == 1 and i == 0:  # 入断线:
                _flog = 0
                _a_times += 1
            elif _flog == 0 and i == 0:  # 连续断线:
                _a_times += 1
        if _ping[-1] == 0:
            _a.append(_a_times)
        # print(f"连续掉线时间: {_a}, 连续掉线次数: {len(_a)}, 不连续掉线次数: {sum(_a)}")
        return max(_a), len(_a), sum(_a), _a


def dirPing(dir, prefix='ping'):
    """文件夹中的全部文件"""
    os.chdir(dir)
    files = [i for i in os.listdir('.') if i.startswith(prefix)]
    print(files)
    for _file in files:
        _p = PingParse(_file, 'gbk', 500)
        print(_p.offlineList)
        STR = (f'{_p.datetime}  {_p.host}'.center(60, "*"),
               f'\n收集数据 {len(_p.ping)} 条'
               f'共掉线 {_p.OfflineAllTimes} 次, 占 {100 * _p.OfflineAllTimes / len(_p.ping):.2f}%'
               f'\n连续掉线 {_p.offlineContinuous} 次, 最长单次 {_p.offlineMax}, '
               f'平均每 {len(_p.ping) / _p.offlineContinuous:.2f} 分钟掉线一次',
               '\n', str(_p.offlineList),
               f'\n没掉线最长时延 {_p.pingMax}ms, 最短时延 {_p.pingMin}ms, 平均时延 {_p.pingAve:.3f}ms'
               '\n\n\n'
               )

        with open("解析Ping结果.txt", 'a', encoding='gbk') as f:
            f.write(''.join(STR))


if __name__ == '__main__':
    # fileName = 'c:/users/LCQ/Desktop/ping7月17日18时5分.log'
    # a = PingParse(fileName, 'gbk')
    # print(a.__dict__)
    # dirPing('c:/users/LCQ/Desktop/ping')
    p = PingParse('D:/qq.txt')
