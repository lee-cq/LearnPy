# -*- coding:utf8
import os, re

import socket, pywifi


def get_host_ip():
    """
    查询本机ip地址
    :return: ip
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    return ip


def get_wifi_card_names():
    return [wifi_card_obj.name() for wifi_card_obj in pywifi.PyWiFi().interfaces()]


def get_wifi_obj_by_name(name):
    for wifi_card_obj in pywifi.PyWiFi().interfaces():
        if name.upper() in wifi_card_obj.name().upper():
            return wifi_card_obj
    return -1


def get_wifi_ssid_by(wifi_card: pywifi.PyWiFi.interfaces):
    wifi_card.

if __name__ == '__main__':
    print(get_wifi_obj_by_name('intel'))
