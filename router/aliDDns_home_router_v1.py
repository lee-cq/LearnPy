#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : aliDDns_home_router_v1.py
@Author     : LeeCQ
@Date-Time  : 2020/3/13 18:55

19351326686185472   AAAA    home-router
19351145713041408   A       test

ip -6 neighbor show |grep 'lladdr'   获取IP地址

*********************************
* v.1.0
    1. 查询域名的记录和备注。            - ok
    2. 查询本地当前的 Mac + ipv6 信息    - ok
    3. 在备注中解析MAC和记录的映射关系    - ok
    4. 比对MAC - IP 的变化               - ok
    5. 更新有变化的信息                 - ok
    6. 返回结果                         - ok

*v.1.1
    1. 新增logger记录功能到aliyun log server  - ok
    2. 新增 程序出粗或者更新失败时微信提醒功能   - ok

*v.1.2
    1. 修改从控制台日志输出等级为 warning             - ok
    2. 修改 openwrt -> 计划任务 中 重定向文件追加到文件  - ok
    3. 修改 汇总运行结果的Aliyun Log 格式              - ok
    4. 新增Warning - 来记录更新历史记录                - ok

*v.1.3
    1. 优化IP更新逻辑：要求前缀与路由器保持一致        - ok
    2. 优化IP更新逻辑：要求IP尽可能的短
    3. 优化更新成功的输出位置                        - ok

******************************************************
"""
import sys
import os.path
import subprocess
import time
import requests
from logger import Logger
from ali_dns_domain import AliyunDNS

# logging.config.fileConfig('./conf/log-aliDDns.conf')  # 配置文件
# logger = logging.getLogger('AliDDns')  # 创建实例

sys.path.append(os.path.abspath('.'))
sys.path.append(os.path.abspath('..'))
endpoint = 'cn-zhangjiakou.log.aliyuncs.com'
AC_ID = ''
AC_S = ''
DOMAIN = 'd6.leecq.xyz'
SQL = 't.sql.leecq.xyz'
REMARK_SPLIT = '。 '
NameToLevel = {''}

LEVEL = sys.argv[1] if len(sys.argv) > 1 else 'INFO'

file_log = "D:/log/AliDDns.log" if sys.platform.upper().startswith('WIN') else "/sd/log/AliDDns.log"
logger = Logger('AliDDns-v.1.2', LEVEL).ali(endpoint=endpoint, project='ddns', log_store='ddns').file(
    file_log).console(level='debug').get_logger


def send_wechat(title, message):
    """发送一则消息到微信"""

    return requests.get(f'https://sc.ftqq.com/SCU90747T820f897a5e95e243fd7508afb018aaa55e782af3de2fe.send?'
                        f'text={title}&desp={message}')


class GetIp:
    """获取现在的IP地址

    只返回有变更的IP
    """

    def __new__(cls, *args, **kwargs):
        _r = dict()
        _r.update(cls.get_ip())
        _r.update(cls.get_neighbor(list(_r.values())[0].split('::')[0]))  # 路由器的前缀
        return _r

    @staticmethod
    def get_neighbor(prefix):
        """获取网上邻居的IPv6 + MAC"""
        _d = dict()
        __n = os.popen("ip -6 neighbor show |grep -rv 'FAILED'").read().split('\n')
        logger.debug(f'neighbor {__n}')
        # __n = """2409:8a70:8857:fb20:114c:c97a:8a56:fa3d dev br-lan lladdr bc:b8:63:6c:12:7b REACHABLE
        # fe80::9d:f660:f11e:3102 dev br-lan lladdr bc:b8:63:6c:12:7b STALE
        # 2409:8a70:8857:fb20:28f9:7801:a984:ee3b dev br-lan lladdr e4:e4:ab:1f:38:b5 STALE
        # 2409:8a70:8857:fb20:e4ec:3063:3bcc:1e8 dev eth0.2 lladdr 64:a6:8f:0d:90:4a STALE
        # fe80::9e44:3dff:fe24:1fcc dev br-lan lladdr 9c:44:3d:24:1f:cc STALE
        # fe80::b2d5:9dff:fee2:356e dev br-lan lladdr b0:d5:9d:e2:35:6e STALE
        # fe80::9c65:8018:516e:f8c9 dev br-lan lladdr 40:a3:cc:a8:95:6c STALE
        # fe80::1 dev eth0.2 lladdr 2c:97:b1:01:fa:99 router REACHABLE
        # 2409:8a70:8857:fb20:b2d5:9dff:fee2:356e dev br-lan lladdr b0:d5:9d:e2:35:6e STALE
        # fe80::66a6:8fff:fe0d:904a dev eth0.2 lladdr 64:a6:8f:0d:90:4a STALE
        # fe80::88a:4170:90e7:c86 dev br-lan lladdr e4:e4:ab:1f:38:b5 STALE
        # 2409:8a70:8857:fb20:b061:569b:88:ea4f dev br-lan lladdr 40:a3:cc:a8:95:6c STALE
        # """.split('\n')
        for _n in __n:
            _n = _n.strip().split(' ')
            if len(_n) >= 6 and _n[0].startswith(prefix) and ':' in _n[0] and ':' in _n[4]:
                _mac, oldIp = _n[4].upper(), _d.get(_n[4].upper())
                logger.debug(f'TYPE - oldIp - {type(oldIp)}')
                if isinstance(oldIp, str):
                    if len(oldIp) > len(_n[0]):  # 实现更短的ip
                        logger.debug(f'[+] 更新了更短的IP地址：{_mac}: {_n[0]}')
                        _d.update({_n[4].upper(): _n[0]})
                    else:
                        logger.debug(f'[!] 忽略了更长的IP地址：{_mac}: {_n[0]}')
                else:
                    logger.debug(f'[+] 添加了IP地址：{_mac}: {_n[0]}')
                    _d.update({_n[4].upper(): _n[0]})
        return _d

    @staticmethod
    def get_ip():
        """获取本机的IPv6地址，"""
        # interface='eth0'
        interface = 'br-lan'
        output = subprocess.getoutput(f'ifconfig {interface}').split('\n')
        # output = """br-lan    Link encap:Ethernet  HWaddr 1C:40:E8:11:16:A8
        #   inet addr:192.168.1.1  Bcast:192.168.1.255  Mask:255.255.255.0
        #   inet6 addr: 2409:8a70:8859:e5a0::1/64 Scope:Global
        #   inet6 addr: fe80::1e40:e8ff:fe11:16a8/64 Scope:Link
        #   UP BROADCAST RUNNING MULTICAST  MTU:1500  Metric:1
        #   RX packets:3714727 errors:0 dropped:0 overruns:0 frame:0
        #   TX packets:5390675 errors:0 dropped:0 overruns:0 carrier:0
        #   collisions:0 txqueuelen:1000
        #   RX bytes:1693368635 (1.5 GiB)  TX bytes:4745220365 (4.4 GiB)""".split('\n')
        mac = output[0].strip()[-17:]
        ip = [_.strip().split(' ')[2].split('/')[0] for _ in output
              if _.strip().startswith('inet6') and _.strip().endswith('Global')][0]
        return {mac.upper(): ip}


class Update:
    """更新解析记录"""

    def __init__(self):
        self.aliDnsClient = AliyunDNS()
        self.old_recodes = self.aliDnsClient.ali_dns_get_list(DOMAIN)
        self.now_ips = GetIp()

    def choose_ip(self, record: dict) -> (dict, bool):
        """判断MAC和IP地址是否变化"""
        # logger.debug(record)
        _remark = record.get('Remark')
        if _remark:
            if REMARK_SPLIT in _remark:
                _mac = _remark.split(REMARK_SPLIT)[0].replace('_', ':').upper()
                logger.debug(f'RR: {record["RR"]}, MAC: {_mac in self.now_ips} ')
                logger.debug(f'{record["Type"]}  {record["Value"]}  {self.now_ips.get(_mac)}')
                if _mac in self.now_ips and record['Type'] == 'AAAA' and record['Value'] != self.now_ips.get(_mac):
                    logger.debug(f'{record["RR"]}: {record["Value"]} -> {self.now_ips[_mac]}')
                    record['oldValue'] = record['Value']
                    record['Value'] = self.now_ips[_mac]
                    record['mac'] = _mac
                    record['Remark'] = self.new_remark(_remark)
                    return record
        return False

    @staticmethod
    def new_remark(o: str) -> str:
        """更新Remark中的时间"""
        o3 = time.strftime('UP.%Y%m%d%H%M%S')
        if REMARK_SPLIT in o:
            _ol = o.split(REMARK_SPLIT)
            while len(_ol) < 3:
                _ol.append(' ')
        else:
            _ol = [o, ' ', ' ']
        _ol[2] = o3
        logger.debug(f'New Remark : {REMARK_SPLIT.join(_ol)}')
        return REMARK_SPLIT.join(_ol)

    def update_record(self, nr):
        """更新解析记录"""
        __d = self.aliDnsClient.ali_dns_update_record(_record_id=nr['RecordId'],
                                                      _rr=nr['RR'],
                                                      _value=nr['Value'],
                                                      _type=nr['Type']
                                                      )
        time.sleep(0.1)
        __m = self.aliDnsClient.ali_dns_update_remark(_record_id=nr['RecordId'],
                                                      _remake=nr['Remark']
                                                      )
        time.sleep(0.05)
        return __d, __m

    def update(self, record, is_error, err):
        """更新逻辑处理"""
        rc, rm = self.update_record(record)
        logger.debug(f'rc {rc}')
        logger.debug(f'rm {rm}')

        if "Code" in rc:
            is_error = True
            err += f'记录更新失败：code={rc.get("Code")}:{rc.get("Message")}; '
            logger.error(err)
        else:
            logger.warning(f'{record["RR"]}({record["RecordId"]}) [{record["oldValue"]} -> {record["Value"]}]')

        if "Code" in rm:
            is_error = True
            err += f'备注更新失败：code={rc.get("Code")}:{rc.get("Message")}; '
        return is_error, err

    def run(self):
        """RUN"""
        logger.debug(f'OLD_RECORD: {self.old_recodes}')
        logger.debug(f'NOW_IPS: {self.now_ips}')
        ERROR_LIST, num_up = [], 0
        for record in self.old_recodes:
            is_error, err = False, str(record.get('Remark')) + '; '
            record = self.choose_ip(record)
            # record = False
            if record is not False:
                num_up += 1
                try:
                    self.update(record, is_error, err)
                except Exception as _e:
                    is_error = True
                    err += f'客户端引发的异常：{_e}'

                if is_error:
                    logger.error(err)
                    ERROR_LIST.append(err)
                else:
                    logger.info(f'更新{record["RR"]}IP地址成功')

        logger.info(f'*** 更新{num_up}条记录，成功 {num_up - len(ERROR_LIST)}，失败{len(ERROR_LIST)}条 ***')

        if not ERROR_LIST:
            return 0
        else:
            Error = '\n'.join(ERROR_LIST)

            send_wechat('Router DDNS Error', f'{Error}')
            return len(ERROR_LIST)


def main():
    """逻辑运行"""
    import traceback

    try:
        Update().run()
    except Exception as e:
        logger.exception(f'主函数的致命错误： {e}')
        send_wechat(f'Router DDNS Main Error', f'主函数的致命的错误: {e}\n {traceback.format_exc()}')


if __name__ == '__main__':
    main()
