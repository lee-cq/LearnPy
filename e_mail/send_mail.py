#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : send_mail
@Author     : LeeCQ
@Date-Time  : 2020/2/21 13:07

发送邮件
"""

import smtplib
from email import encoders
from email.header import Header
from email.mime.text import MIMEText
from email.utils import parseaddr, formataddr

__all__ = ['SendMailBase', 'SendMailFromQQ149', 'SendMailFromQQ',
           'send_text_mail', 'send_mail_from_149'
           ]


class SendMailBase(smtplib.SMTP):
    """发送邮件的类 -

    未来期望实现 -
        1. 发送图片，
        2. 发送附件
        3. 批量发送邮件

    """

    def __init__(self, host, port, local_hostname=None,
                 timeout=object(), source_address=None,
                 user: str = None, passwd: str = None
                 ):
        super().__init__(host, port, local_hostname, timeout, source_address)

        if host and user and passwd:
            self.login(user, passwd)

    def __call__(self, *args, **kwargs):
        return self

    @staticmethod
    def create_MimeText(sender_name, sender_addr, receiver_name, receiver_addr, subject, massage) -> MIMEText:
        """创建text的邮件正文

        :return: MIMEText对象
        """
        msg = MIMEText(massage, 'plain', 'utf-8')
        msg['From'] = _format_addr(f'{sender_name} <%s>' % sender_addr)
        msg['To'] = _format_addr(f'{receiver_name} <%s>' % receiver_addr)
        msg['Subject'] = Header(subject, 'utf-8').encode()
        return msg

    def send_text_mail(self, to_addr, subject, massage, user_name, receiver_name):
        """发送一封邮件

        :return:
        """
        massage = self.create_MimeText(user_name, self.user, receiver_name, to_addr, subject, massage)
        return self.sendmail(self.user, to_addr, massage)



class SendMailFromQQ(SendMailBase):
    """从QQ邮箱发出邮件，需要指定账号密码！"""
    def __init__(self, local_hostname=None, timeout=object(), source_address=None,
                 user: str = None, passwd: str = None):
        host, port = 'smtp.qq.com', 25
        super().__init__(host, port, local_hostname, timeout, source_address, user, passwd)


class SendMailFromQQ149(SendMailFromQQ):
    """从QQ149发出邮件！"""
    def __init__(self, local_hostname=None, timeout=object(), source_address=None, ):
        user, passwd = '1491311784@qq.com', 'gfpvtffnkoyigjhb'
        super().__init__(local_hostname, timeout, source_address, user=user, passwd=passwd)


def _format_addr(s):
    name, addr = parseaddr(s)
    return formataddr((Header(name, 'utf-8').encode(), addr))


def send_text_mail(host, user, passwd, to_addr, subject, massage, port=25, user_name='', receiver_name=''):
    """发送邮件的基本实现 - 发送一封纯文本邮件

    :param host: SMTP的主机
    :param port: SMTP的端口
    :param user: 登录SMTP服务器的用户
    :param passwd: 登录SMTP用户的密码
    :param user_name: 发件人的名字，用于友好的显示发件人
    :param to_addr: 收件地址
    :param receiver_name: 接收者的名字
    :param subject: 邮件主题
    :param massage: 邮件的正文
    :return: 0 - 或者出错
    """
    from_addr = user
    password = passwd
    smtp_server, port = host, port
    msg = MIMEText(massage, 'plain', 'utf-8')
    msg['From'] = _format_addr(f'{user_name} <%s>' % from_addr)
    msg['To'] = _format_addr(f'{receiver_name} <%s>' % to_addr)
    msg['Subject'] = Header(subject, 'utf-8').encode()

    server = smtplib.SMTP(smtp_server, 25)
    server.set_debuglevel(1)
    server.login(from_addr, password)
    server.sendmail(from_addr, [to_addr], msg.as_string())
    server.quit()

def send_mail_from_149(to_addr, subject, massage, user_name='', receiver_name=''):
    """从149邮箱发送邮件的基本实现"""
    return send_text_mail('smtp.qq.com', '1491311784@qq.com', 'gfpvtffnkoyigjhb',
                          to_addr, subject, massage, port=25, user_name=user_name, receiver_name=receiver_name)


if __name__ == '__main__':
    send_text_mail('smtp.qq.com', '1491311784@qq.com', 'gfpvtffnkoyigjhb', 'lee_cq@icloud.com', 'SendMailTest', '你好，smtplib!')
