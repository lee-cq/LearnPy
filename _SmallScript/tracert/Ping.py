"""
Ping at list of IP address for getting a information of internet package lose.
"""
import os, time, random, threading
from tkinter_ import *


def open_file_ping(path):
    with open(f"{path}/ping.txt", mode="r", encoding="gbk") as ping:
        info = ping.read().split("\n")
    return info[-5:]


def nowTime():
    a = time.strftime("%Y-%m-%d %H:%M:%S")
    return "[" + a + "] "


def chooseIP():
    IPlist = ['10.226.10.21', 'qq.com', 'baidu.com', '100.64.0.1', 'taobao.com']
    return IPlist[random.randint(0, len(IPlist) - 1)]


def main():
    outFilePath = r"C:/_log"
    Time = 100
    IP = chooseIP()
    # print(f"开始Ping {IP} {Time}次")
    breakTime = 10

    close = threading.Thread(target=PyExit, args=(Time+1, ))
    close.start()

    while breakTime:
        try:
            os.system(f"echo *************************************** >> {outFilePath}/ping.txt"
                      f"echo {nowTime()} >> {outFilePath}/ping.txt")
            os.system(f"ping -n {Time} -w 1000 {IP} >> {outFilePath}/ping.txt")
            Ping = open_file_ping(outFilePath)
            # print(Ping)
            Ping[0] = IP + Ping[0][-13:]
            ping_str = "\n" + nowTime() + Ping[0] + Ping[1][8:] + Ping[3][4:]
            # print(ping_str)
            with open(f"{outFilePath}/Ping_log.txt", encoding="gbk", mode="a") as log:
                log.write(ping_str)
            # input("按回车键终止")
            break
        except IndexError:
            # print("ping 失败，\n"
            #      "*****************\n"
            #      "脚本退出...")
            # input("按回车键终止")
            exit(-1)
        except FileNotFoundError:
            #print("文件没找到")
            # input("按回车键继续")
            os.system(f"{nowTime()} > {outFilePath}/ping.txt")
            os.system(f"ping -n {Time} -w 1000 {IP} >> ping.txt")
            breakTime -= 1


def PyExit(n):
    for i in range(n):
        time.sleep(1)
    PID = os.getpid()
    os.system(f"taskkill /f /pid {PID} > nul")


if __name__ == "__main__":
    main()