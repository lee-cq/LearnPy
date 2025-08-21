#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : formatOutput.py
@Author     : LeeCQ
@Date-Time  : 2020/3/30 14:14

格式化输出
"""


def col_wight(_l: (list, tuple)):
    """取得列宽"""
    __w = [0 for _ in range(len(_l[0]))]
    for __l in _l:  # 遍历所有的列
        for index in range(len(_l[0])):
            if len(__l[index]) > __w[index]:
                __w[index] = len(__l[index])
    return __w


def ipt_list(_l: (list, tuple), separator: str = ' ', fillchar: str = ' '):
    """二元组list输入"""
    _w = col_wight(_l)
    for __l in _l:
        print(separator.join([_l[i].ljust(_w[i], fillchar) for i in _w]))


def ipt_str(_s: str, separator: str = ' '):
    """字符串输入"""
    _l = [[_ for _ in line.strip().split(separator)] for line in _s.split('\n')]
    ipt_list(_l)


if __name__ == '__main__':
    __s = """2409:8a70:8851:e3e0:34be:ae40:6fed:cd3 dev br-lan lladdr e4:e4:ab:1f:38:b5 used 246/246/223 probes 2 STALE
2409:8a70:8851:e3e0:151d:2108:546b:712d dev br-lan  used 1106/1340/1102 probes 6 FAILED
2409:8a70:8851:e3e0::742 dev br-lan lladdr e4:e4:ab:1f:38:b5 used 61347/61347/61320 probes 1 STALE
fe80::9e99:a0ff:fea5:4760 dev br-lan lladdr 9c:99:a0:a5:47:60 used 24373/24373/24353 probes 2 STALE
2409:8a70:8850:de60::11 dev br-lan lladdr 40:a3:cc:a8:95:6c used 80593/80593/80546 probes 1 STALE
fe80::ca5:6ade:d2a7:9077 dev br-lan lladdr bc:b8:63:6c:12:7b used 418/418/396 probes 1 STALE
2409:8a70:8851:e3e0:dd50:2608:8b77:a608 dev br-lan lladdr 9c:44:3d:24:1f:cc used 3774/3774/3744 probes 1 STALE
2409:8a70:8851:e3e0::9e6 dev br-lan lladdr b0:d5:9d:e2:35:6e ref 1 used 19/19/19 probes 1 REACHABLE
2409:8a70:8850:de60:9c65:8018:516e:f8c9 dev br-lan lladdr 40:a3:cc:a8:95:6c used 80375/80375/80325 probes 1 STALE
fe80::66a6:8fff:fe0d:904a dev br-lan lladdr 64:a6:8f:0d:90:4a used 12381/12381/12355 probes 1 STALE
fe80::10a3:b2dc:426:b901 dev br-lan lladdr e4:e4:ab:1f:38:b5 used 787/787/743 probes 1 STALE
2409:8a70:8851:e3e0:7dfb:fb:5dde:bf06 dev br-lan lladdr bc:b8:63:6c:12:7b used 423/423/401 probes 1 STALE
2409:8a70:8851:e3e0:1025:e9c:f518:e9f4 dev br-lan lladdr e4:e4:ab:1f:38:b5 used 14368/14368/14338 probes 1 STALE
fe80::e647:90ff:fe4b:b577 dev br-lan lladdr e4:47:90:4b:b5:77 used 1167/1167/1124 probes 1 STALE
2409:8a70:8851:e3e0:9e44:3dff:fe24:1fcc dev br-lan lladdr 9c:44:3d:24:1f:cc used 71068/71068/71042 probes 1 STALE
fe80::18ad:fe4f:3258:f846 dev br-lan lladdr e4:e4:ab:1f:38:b5 used 14362/14362/14333 probes 1 STALE
2409:8a70:8851:e3e0:2494:4122:ad58:c7d2 dev br-lan  used 63342/63459/63339 probes 6 FAILED
2409:8a70:8851:e3e0::11 dev br-lan lladdr 40:a3:cc:a8:95:6c ref 1 used 13/13/13 probes 1 REACHABLE
fe80::b2d5:9dff:fee2:356e dev br-lan lladdr b0:d5:9d:e2:35:6e ref 1 used 14/14/14 probes 1 REACHABLE
2409:8a70:8851:e3e0:d1e4:f0fd:a159:34cd dev br-lan lladdr e4:e4:ab:1f:38:b5 used 14689/14689/14672 probes 1 STALE
fe80::9e44:3dff:fe24:1fcc dev br-lan lladdr 9c:44:3d:24:1f:cc used 3769/3769/3740 probes 1 STALE
2409:8a70:8850:de60:151d:2108:546b:712d dev br-lan lladdr e4:47:90:4b:b5:77 used 80606/80606/80561 probes 1 STALE
2409:8a70:8851:e3e0:9c6f:21cb:a04a:fd20 dev br-lan lladdr 40:a3:cc:a8:95:6c ref 1 used 33/0/33 probes 1 REACHABLE
2409:8a70:8850:de60:9e99:a0ff:fea5:4760 dev br-lan lladdr 9c:99:a0:a5:47:60 used 79533/79533/79499 probes 3 STALE
2409:8a70:8851:e3e0:9c65:8018:516e:f8c9 dev br-lan lladdr 40:a3:cc:a8:95:6c ref 1 used 7/7/7 probes 1 REACHABLE
2409:8a70:8851:e3e0:4956:e3b9:ddbc:cc1c dev br-lan lladdr 64:a6:8f:0d:90:4a used 4230/4230/4186 probes 1 STALE
2409:8a70:8851:e3e0:5dfa:828f:a9f7:6b5a dev br-lan lladdr 9c:99:a0:a5:47:60 used 26758/26757/26728 probes 1 STALE
fe80::b466:db95:e39d:5899 dev ztrtaqstkt lladdr 16:14:fa:42:ef:23 used 49210/49269/49209 probes 0 STALE
2409:8a70:8851:e3e0:2135:c52:98e7:baab dev br-lan  used 2333/2518/2330 probes 6 FAILED
fe80::9c65:8018:516e:f8c9 dev br-lan lladdr 40:a3:cc:a8:95:6c used 57/57/29 probes 1 STALE"""
    ipt_str(__s, ' ')
