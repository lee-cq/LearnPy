#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : query_api.py
@Author     : LeeCQ
@Date-Time  : 2022/1/10 12:51
"""

from requests import Session


class Client:
    """APi客户端"""
    DOMAIN = 'http://nas.lan:5000'

    def __init__(self, domain):
        self.session = Session()

    def domain_get(self, url, *args, **kwargs):
        """GET"""
        return self.session.get(self.DOMAIN + url, *args, **kwargs)

    def domain_post(self, url, *args, **kwargs):
        """POST"""
        return self.session.post(url=self.DOMAIN + url, *args, **kwargs)

    def login(self, user, passwd):
        """登录"""
        self.domain_get(f'/webapi/auth.cgi?api=SYNO.API.Auth&version=3&method=login&account={user}&passwd={passwd}')

    def query_api(self):
        pass
