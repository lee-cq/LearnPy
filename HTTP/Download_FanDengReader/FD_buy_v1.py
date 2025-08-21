#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : FD_buy_v1.py
@Author     : LeeCQ
@Date-Time  : 2020/3/10 16:57
"""

from HTTP.Download_FanDengReader.common import Common


class FDBuy(Common):
    """购买樊登读书VIP
    POST https://gateway-api.dushu.io/order-orchestration/orderWeb/appOrder/v100/create
    DATA {"productType":11,"appId":"2001","orderType":6,"token":"20200310FaRdWEhX7P2Hgzquewc",
         "productInfoMap":{"count":0,"productId":"200000247"}
         }  -  无法成功

    """
