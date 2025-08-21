# coding:utf8
import time, socket
from os.path import exists
from os import mkdir

__all__ = ['f_ipv4', 'f_logRepeat', 'f_infoEmail126', 'f_infoEmailQq', 'f_logSent', 'f_logError',
           '_str126', '_strQq', '_strICloud']

# 定义常量 - Constant
if not exists('./_sup'): mkdir('./_sup')                      # make sure the Dir has './_sup'.
f_ipv4 = './_sup/ipv4.ini'                                   # Configuration file - The File save last address of IPv4.
f_logRepeat = './_sup/LogRepeat.txt'
f_logSent = './_sup/LogSent.txt'                             # 保存日志的文件
f_logError = './_sup/ErrorTraceback.log'                     # 保存错误回朔的文件
f_infoEmailQq = './_sup/info_qqEmail.ini'                        # 保存-邮件配置信息
f_infoEmail126 = './_sup/info_126Email.ini'
ipv4 = socket.gethostbyname(socket.gethostname())           # Get IPv4 address.
nowTime = time.strftime("%Y-%m-%d %H:%M", time.localtime())  # Now Time
_str126 = """###注意字符串中禁止包含空格。可以不包含引号。
####删除文件后可以重新生成。
    receiver = ''      # 收件人 (List or Str)
    sender = ''         # 发件人
    mailHost = "smtp.126.com"           # SMTP 服务器
    mailUser = ""       # User
    mailPasswd = ""     # Passwd"""
