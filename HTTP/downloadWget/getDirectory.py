"""
get a Directory
"""

import os, requests, re
from requests.exceptions import *
header = {'User-Agent': 'Mozilla/5.0 (Windows; U; Windows NT 6.1; en-US; rv:1.9.1.6) Gecko/20091201 Firefox/3.5.6'}


def getHtml(url):
    """
    get a code from a html through url.
    :param url:
    :return: A str about the html.
    """
    global page
    try:
        page = requests.get(url, headers=header, timeout=3)
        page.encoding = "utf-8"
        if page.status_code is 200:
            page = page.text
        else:
            print("网页获取获取错误。")
            return 'Error'
    except ConnectionError:
        print("连接错误")
        return 'Error'
    except TimeoutError:
        print("连接超时")
        return 'Error'
    except ReadTimeout:
        print("连接超时")
        return 'Error'
    if not os.path.exists('./Support'):
        os.mkdir('./Support')
    with open("./Support/tempHTML.html", mode='w', encoding='utf8')as f:
        f.write(f"{page}")
    return page


def item(text):
    """

    :param text:
    :return:
    """
    urlHard = 'https://eternallybored.org/misc/wget/src/'
    urlLast = re.findall(r'<a href="(.*?)">.*?</a>', text)
    listUrl = []
    for url in urlLast:
        urlDir = urlHard + url
        listUrl.append(urlDir)
    if len(listUrl) is 0:
        return 'Error'
    if not os.path.exists('./Support'):
        os.mkdir('./Support')
    with open('./Support/directoryURL.txt', mode='w', encoding='utf8') as f:
        # f.write(f'{name}\n')
        for i in listUrl:
            f.write(f'{i}\n')
    return listUrl


def main(url):
    """
    The function can finish the script all of things.
    Convenient for other script calls.
    :param url: Directory URL
    :return: successful or error
    """
    #
    html = getHtml(url)
    if html is 'Error':
        print(f"Directory HTML文件获取失败。（{url}）")
        return 'Error'
    #
    listUrlDir = item(html)
    if listUrlDir is 'Error':
        print("没有找到合适的URL")
        return 'Error'
    return listUrlDir


if __name__ == '__main__':
    URL = 'https://eternallybored.org/misc/wget/src/'
    main(URL)
