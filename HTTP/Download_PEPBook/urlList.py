"""
Get a Str List.
"""

coverURL = ''
page_last = 'http://old.pep.com.cn/czsw/jshzhx/tbjxzy/xshyshu/8xshp/201009/t20100908_887573.htm'
coverURL = 'http://old.pep.com.cn/czsw/jshzhx/tbjxzy/xshyshu/8xshp/201009/t20100908_887682.htm'
urlList = []
x = 683

while True:
    x -= 1
    url = f'http://old.pep.com.cn/czsw/jshzhx/tbjxzy/xshyshu/8xshp/201009/t20100908_887{x}.htm'
    # print(url)
    urlList.append(url)
    if x == 573:
        break

