#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : xml2dict
@Author     : LeeCQ
@Date-Time  : 2021/7/3 10:54

"""
from xml.etree import ElementTree

F_XML = r'./log.xml'

et = ElementTree.parse(F_XML)
aa = et.findall('./plist/dict/array')

