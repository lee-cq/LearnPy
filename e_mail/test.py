import poplib
import base64
import time
from email.parser import Parser  # 用来解析邮件主题
from email.header import decode_header  # 用来解析邮件主题
from email.utils import parseaddr  # 用来解析邮件来源

# a = (b'+OK', [b'Received: from 17.58.6.49 (unknown [17.58.6.49])', b'\tby newmx31.qq.com (NewMx) with SMTP id ', b'\tfor <1491311784@qq.com>; Mon, 28 Oct 2019 19:08:06 +0800', b'X-QQ-FEAT: uky03ZHE9EGjItahm94zQ256jmEo28hUiRievNT/UTJVbxSjQsnQUlkjKezDS', b'\tbOvwGVgGKwHPYFPaxYyXexr9sbPrGzL6scnbpvaMlIDixqdNCtUoixzCic5g9GUff5WlJ0r', b'\twt+waz3tMBe34rhADAFDgW07C3BILOIeWXKurfIlsBDCBnoTQDSqRaOBZ8K+bLXVyOSTi3U', b'\tvlkzFnVefbp2Uxa3lH65o6JZiRhiBilKuJkk79b5AJh86lsT7ZB9o+PBbnfdfOTkbwFZSSZ', b'\t5RMpBgfDXrwOZo', b'X-QQ-MAILINFO: M9mpTqh4QKvq8vCnqM4tAPkMWlJjM11uVaKuAy2Lze+Wf+2Dwf59JzLR+', b'\tsvesUmJ7osorTLyT1r4mNeENoYB9pwT86du6lH5BjUzk6/4KGQlvXpyWBlLq6OgdBvw6MP5', b'\tnEBSbXwHFcnKlU3s6dZGZ0h+KfhhLnV1ieaR9NalgK2y6UUBDPXMLwg=', b'X-QQ-mid: mx31t1572260886t057464ef', b'X-QQ-ORGSender: lee_cq@icloud.com', b'DKIM-Signature: v=1; a=rsa-sha256; c=relaxed/relaxed; d=icloud.com;', b'\ts=1a1hai; t=1572260883;', b'\tbh=UWpfUIgtO+Qk+yIXRqzgsOP1947lEqTw5CeVcDvQ3NQ=;', b'\th=Content-Type:From:Date:Subject:Message-Id:To;', b'\tb=AuIMTIrNFCD71diTGtd0DfEWPwRrZ1c3ugFFkSt17o3+bv0bkb6qlpZvP259QAhS4', b'\t OMaVm2bIiF2BLUvGZGvrmb3dRyE7mG2S4896reFO//YlrHtEp6zin1J/U8nsq/k5QW', b'\t pwy6FFbJodbkKoToFb+ApXqgabt5bg2uMZc1QR6buagRuDXPQhKE4MOGdfGQNb5Rjh', b'\t wd1pZp5NtLJOs8z94SCe4rEKMi1vAIZi3tfsGPnePz5MeT4VkOZNC6+OPo7MtJkE06', b'\t TQdur9c8DBwSmZosMS3p+giBQD4lyFmsxh/iUFcJDckDnrNzS+CxNTcTUfg8c19eh9', b'\t bChO/LceWt2LQ==', b'Received: from [10.21.20.176] (unknown [111.8.124.207])', b'\tby pv50p00im-ztdg10012101.me.com (Postfix) with ESMTPSA id 43D438408C5', b'\tfor <1491311784@qq.com>; Mon, 28 Oct 2019 11:08:03 +0000 (UTC)', b'Content-Type: text/plain; charset=utf-8', b'Content-Transfer-Encoding: base64', b'From: =?utf-8?B?5p2O6LaF576k?= <lee_cq@icloud.com>', b'Mime-Version: 1.0 (1.0)', b'Date: Mon, 28 Oct 2019 19:07:55 +0800', b'Subject: =?utf-8?B?5Lit5paH6Kej56CB5rWL6K+V?=', b'Message-Id: <01118868-D468-4FBE-B12A-88C581F2AE51@icloud.com>', b'To: =?utf-8?B?5p2O6LaF576k?= <1491311784@qq.com>', b'X-Mailer: iPad Mail (17A860)', b'X-Proofpoint-Virus-Version: vendor=fsecure engine=2.50.10434:,, definitions=2019-10-28_05:,,', b' signatures=0', b'X-Proofpoint-Spam-Details: rule=notspam policy=default score=0 suspectscore=0 malwarescore=0', b' phishscore=0 bulkscore=0 spamscore=0 clxscore=1015 mlxscore=0', b' mlxlogscore=626 adultscore=0 classifier=spam adjust=0 reason=mlx', b' scancount=1 engine=8.0.1-1908290000 definitions=main-1910280114', b'', b'DQrkuK3mloflkI3np7DmmK/kuIDkvY3lubTovbsNCuWPkeiHquaIkeeahGlQYWQ=', b''], 2354)
ser = poplib.POP3('pop.qq.com')
ser.user('1491311784@qq.com')
ser.pass_('fxvvlznnwkclheic')
# 获得邮件 -----------------------------
a = ser.retr(1)
msg = b'\r\n'.join(a[1]).decode('utf8')
msg = Parser().parsestr(text=msg)
# 解析 主题 ---------------------------
subject = msg['Subject']
value, charset = decode_header(subject)[0]
if charset: value = value.decode(charset)

print('Subject =', value)

# ----解析 发件人 ---------------------
hdr, addr = parseaddr(msg['From'])
name, charset = decode_header(hdr)[0]
if charset: name = name.decode(charset)
print('sender =', name, addr)
# ---- 解析 内容 ---------------------
# msg 是一个email.massage.Massage的对象
content = msg.get_payload(decode=True)
print(content)
content_charset = msg.get_content_charset()  # 获取编码格式

#content = content.decode(content_charset)
print(content.decode(content_charset))