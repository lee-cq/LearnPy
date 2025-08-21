# PyCode_ForPyCharm
 ----------
 date：2019-5-1  
 E-mail:(lee_cq@icloud.com)[lee_cq@icloud.com]  
Lots of shell in this HUB.
.
### pip包即用途：
1. `pip install --upgrade b2`   
    1. backblaze云存储
    2. 命令行直接使用 
2. `pip install requests` 
3. `pip install BitTorrent-bencode` - torrent文件解析
4. `pip install py3-bencode` - torrent 文件解析
5. `pip install Aliyun系列` - 查看 - `cloud-server`包。  
6. `pip install psutil` -> 获取网络信息包
7. `pip install WsgiDAV` -> web服务器
8. `pip install Beautifulsoup4` -> html快速解析工具
    1. `pip install lxml` - `bs4` 的 `lxml` 插件。
9. `pip install mysqlclient` - MySQLClient支持库
10. `pip install pymysql` - 同上-更好用
11. `pip3 install DBUtils` - DB连接池


----
### 已经存在的项目
1. 下载PEP的电子书 - 已经废弃
2. HTTP - 
    1. 学习HTTP下载
    2. flask框架认识
3. Download1024 - 下载1024上的相关内容。
4. MOOC - 在MOOC上学习的相关文件
5. life and heart - (未完成) 下载 人生与人心-陈果
6. python - 初学python时的一些小玩意
    1. CGI网络编程入门 - 未完成
    2. flask框架 入门
    3. FTP服务器搭建
    4. 初接触pychram相关的文件 - 已经不记得在干啥了
    5. 学生成绩管理系统 - 未完成
    6. 小脚本 - 使用小工具
7. 自动关机实用程序
8. TxtDownload - 下载小说 
9. WiFi - 自动连接学校Wifi - 完美
10. 源码 - 电话号码存储器 - 教学文件
    
----
### 学习记录
#### 2019-10-13
1. 学习关于使用python发送邮件的相关内容。 (./e-mail)
2. 写了一个文件格式化读入的函数，可以帮助修改内容。(./IO_file)
---
#### 2019-10-16
1. 更改文件结构。
2. 更新 ./e-mail/ 文件内容。
3. `./_SmallScript/unzip.py` -> 新建-批量解压缩文件
	1. os.system() 与 os.popen() 的区别.
		1. os.system 不能正常处理传递的有空格的文件路径，即使路径有引号。而 os.popen()正常。
		2. os.system 把运行内容输出到控制台，没有返回值。
		3. os.popen 把运行结果以文本字符串的方式返回，而不会输出到控制台。即，控制台上没内容。
	2. WinRaR.exe 的使用方法，参见winarar.chm说明书。主要使用的命令和参数，如下：
		1. 命令 a -r(递归子文件夹) -ibck(后台) -ag(以当前date-time生成掩码) "压缩后的文件名" "要添加的文件夹"
		2. 命令 x -or(自动重命名文件) -ibck(后台)  "压缩文件" "解压路径\"(一定要以"\"结尾)
		3. -ilog[FileName] 记录错误日志到文件。 -> 没有试过
		4. -isnd- 关闭声音 -> 没有试过
4. 重写 `./_SmallScript/DataUsage.py` -> 统计 流量使用情况
	1. 完善文件的 _注释_
	2. round(float, int) 函数返回 float的四舍五入结果，保留int位。
	3. psutil 模块 (pip install psutil)
		1. psutil.net_io_counters() 函数得到当前的数据量，主要用到它的两个属性(.bytes_recv and .bytes_sent)
---
#### 2019-10-20
1. 修改 `./_SmallScripts/DataUse.py` <- 2019-10-16(4)
    1. 加入邮件模块 - 代码来源`./sup/e-mail/m_sendEmail.py`
        1. From:1491311784@QQ.com  To: lee_cq@icloud.com
        2. smtp - 创建SMTP服务实例：ser = smtplib.SMTP(host=mailHost)  # 建立SMTP链接的实例, (从3.7开始实例化需要指定Host)
            1. ser.connect(host, port)  
            2. ser.login(user, passwd), 
            3. ser.sendmail(From, To, Msg)
        3. msg - 创建邮件消息实例 msg = MIMEText(msg, 'plain', 'utf-8')  # 创建消息实例 内容 格式（plain，html） 编码
            1. msg['title'] = Header(title, 'utf-8')  # 消息的 主题或标题
            2. msg['From'] = 'str(Sender)'
            3. msg['To'] = 'str(receive)'
        4. 可能遇到的Error
            1. 发件人与msg中的不匹配是可能会被 退信 522
    2. 同行覆盖输出： `print('\r msg', end='', flush=True)` 
.
----
#### 2019-10-26
1. 学习Python-Class：
    1. [Class初级](https://www.cnblogs.com/wupeiqi/p/4493506.html)
    2. [Class进阶](https://www.cnblogs.com/wupeiqi/p/4766801.html)
2. 学习Python-参数：[_*args, **kwargs_](https://www.cnblogs.com/zhangzhuozheng/p/8053045.html)
---
#### 2019-10-27 & 28
1. 更改文件结构： -> 精简主目录
    1. 移动 `/Download1024` & `/DownloadPepBook` 到 `/HTTP`
    2. 移动 `/life_and_heart` 到 `/MOOC`
2. 用 `class` 重写 `SendMail & ReceiveMail` 至此，类的学习入门。
3. 着手开始写 `mail互交操作` 的小程序。
4. 尝试用自己的想法处理 `fn(*args, **kwargs)` 参数。