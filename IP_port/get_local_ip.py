# coding: utf8
import psutil, socket


def get_ip_list_by_socket():
    pass


def get_ipv4_allInterface() -> dict:
    """获取所有的网卡名称和其ip地址，不包括回环

    :return: dict {network_card: ip}
    """

    netCard_info = {}
    for k, v in get_ip_list_allInterface_by_psutil().items():  # 遍历所有网卡 - 包括 虚拟网卡；
        for item in v:  # 遍历网卡内信息；
            if '.' in item and item != '127.0.0.1':  # 判断内容
                print(k, '---', '*0*', item, '*1*', item)
                netCard_info[k] = item
    return netCard_info


def get_ip_list_allInterface_by_psutil() -> dict:
    """获取本机的所有接口的所有ip地址"""

    return {k: [item.address for item in v] for k, v in psutil.net_if_addrs().items()}


def get_ip_list_by_psutil(interface: str) -> list:
    """获取网卡上的所有地址列表"""
    info = psutil.net_if_addrs().get(interface)
    _ip_list = []
    for i in info:
        # if str(i.family) == "AddressFamily.AF_INET6":
        _ip_list.append(i.address)
    return _ip_list


def get_ipv6(interface: str) -> str:
    """ 获取网卡的IPv6地址"""

    _v6list = get_ip_list_by_psutil(interface)
    local = [i for i in _v6list if i.upper().startswith('FE80')][0][-9:]
    for i in _v6list:
        if not i.upper().startswith('FE80') and i.endswith(local):
            return i
    return ''


if __name__ == '__main__':
    i = get_ipv6('WLAN')
    print(i)
    # print(get_ip())
