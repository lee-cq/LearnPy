# 判断一个字符串是否有汉字
#! /usr/bin/python
# -*- coding: utf-8 -*-
import re
zhPattern = re.compile(u'[\u4e00-\u9fa5]+')
#一个小应用，判断一段文本中是否包含简体中：
contents=u'在，是：有'
match = zhPattern.search(contents)
print(match)
if match:
    print("%s"% match.group(0))
else:
    print(u'没有包含中文')