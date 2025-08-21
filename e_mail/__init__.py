#!/usr/bin/python3
# -*- coding: utf-8 -*-

mail_account = {
                'leecq_test@163.com': '',
                }

from .send.cl_send_mail import SendMailFrom149
from .send_mail import *


__all__ = ['SendMailFrom149', 'send_mail', 'send_text_mail', 'send_mail_from_149',
           'SendMailBase', 'SendMailFromQQ', 'SendMailFromQQ149'
           ]
