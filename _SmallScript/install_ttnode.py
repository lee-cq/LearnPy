#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
@File Name  : install_ttnode
@Author     : LeeCQ
@Date-Time  : 2021/2/25 22:50
#!/bin/bash

# 1. 检查是否已经安装了ttnode
#   1.1 是 -> 确认移除
#      1.1.1 是 -> 移除 & 退出
#      1.1.2 否 ->  退出

# 2. 安装引导
#   2.1 添加用户: ttnode:ttnode(组:用户名)
#   2.2 磁盘挂载选项:
#     2.2.1 是否用额外的数据盘:
#       2.2.1.1 是: 选择盘符
#   2.3 是否为64位系统:

# 3. 安装
#   3.1 下载32 or 64 位二 进制文件:
#   3.2 构造ttnode.service文件
#   3.3 启动守护进程
"""

import os

# import platform

SERVICE_NAME = 'ttnode'
USERNAME = 'ttnode'
SUCCESS = True  # 成功
FAIL = False  # 失败

BASE_DIR = '/home/ttnode/'
SERVICE_FILE_PATH = '/lib/systemd/system/ttnode.service'  # service文件
TTNODE_PATH = BASE_DIR + 'ttnode.exec'  # 主程序文件
START_SH = BASE_DIR + 'start.sh'
TTNODE_DATA_PATH = BASE_DIR + 'data/'  # 数据目录

URL_TTNODE_64 = 'http://o7coj731m.bkt.clouddn.com/tiantang/arm64/ttnode_172'
URL_TTNODE_32 = 'http://o7coj731m.bkt.clouddn.com/tiantang/arm32/ttnode_172'

is_installed = f'{SERVICE_NAME}.service not found' not in os.popen(f'systemctl start {SERVICE_NAME} 2>&1').read()


def system_bit():
    """返回系统的位数 64| 32"""
    _cmd = 'uname -a'
    _64 = ['arm-64', 'arm64', 'arm_64', 'aarch64']
    if not exec_system(_cmd):
        _in = input('获取Linux系统版本失败, 手动输入(64|32): ')
        if _in in ['64', '32']:
            return _in

    uname = exec_popen(_cmd)
    for _ in _64:
        if _ in uname:
            return '64'
    return '32'


def exec_system(cmd) -> bool:
    """执行一个系统指令"""

    return SUCCESS if os.system(cmd) == 0 else FAIL


def exec_popen(cmd):
    """执行一条指令, 返回内容"""

    return os.popen(cmd + ' 2>&1').read()


def input_bool(msg, default=None) -> bool:
    """输入转化bool"""

    _n = 3
    true_list = ['Y', 'Yes', '64']
    false_list = ['N', 'No', '32']

    _in = input(msg).upper()
    _ok = True if _in in true_list + false_list else False  # 是否合法
    while _n:
        if _ok or default is True:
            return False if _in in false_list else True
        elif _ok or default is False:
            return True if _in in true_list else False
        else:
            print('输入错误: 仅可以输入 (Y, N, Yes, No) 中的一个. ')
            _n -= 1

    raise IOError('连续多次输入错误!')


def disable_service():
    """停止服务"""

    return exec_system(f'systemctl disable {SERVICE_NAME}')


def enable_service():
    """重启服务"""

    return exec_system(f'systemctl enable {SERVICE_NAME}')


def remove_service():
    """卸载服务"""

    return exec(f'rm -rf {SERVICE_FILE_PATH}')


def remove_data():
    """删除数据"""

    return exec_system(f'rm -rf {SERVICE_FILE_PATH}')


def add_user():
    """创建用户"""

    _s = exec_system(f'useradd -m {USERNAME}')
    exec_system(f'mkdir /home/{USERNAME}')
    exec_system(f'mkdir {TTNODE_DATA_PATH}')
    _home = exec_system(f'cd /home/{USERNAME}')
    _user = exec_system(f'grep {USERNAME} /etc/passwd')

    if _home and _user:
        return SUCCESS
    else:
        return FAIL


def mkfs_etx4(div):
    """创建文件系统 (格式化磁盘)"""

    return exec_system(f'mkfs.ext4 {div}')


def mount_disk(_dir):
    """挂载磁盘"""
    _have = exec_popen("fdisk -l |grep Disk |awk '{print $2 $3 $4}'| grep / |grep ':' |grep -v ram")
    _used = exec_popen("df |grep -vi filesystem | grep -vi tmpfs | grep ^/ |grep -v ram |awk '{print $1}'")

    print('当前系统中连接的磁盘: \n' + _have)
    print('当前系统中已挂载的磁盘: \n ' + _used)

    while True:
        disk = input('选择一个磁盘, 或输入[N]不挂载磁盘: ')
        if disk.upper() in ['N', 'No']:
            return SUCCESS
        if disk.startswith('/dev'):
            if disk in _have:
                if disk not in _used:
                    break
                else:
                    print(r'输入的路径已经被挂载, 使用umunt卸载后重试! ')
            else:
                print(f'输入的路径不存在: {disk}')
        else:
            print('请输入全路径 (eg: /dev/sda1)')

    _r = exec_system(f'mount {disk} {_dir}')
    if _r:
        exec_system(f'echo "{disk} {_dir} " > /etc/fstab')

    return


def download_ttnode():
    """下载"""

    _url = URL_TTNODE_64 if system_bit() == '64' else URL_TTNODE_32

    if not exec_system(f'curl -o {TTNODE_PATH} {_url}'):
        raise IOError(f'下载甜糖二进制文件失败: {TTNODE_PATH} {_url}  ')

    print(f'已经将{SERVICE_NAME}  下载到 {TTNODE_PATH}')
    exec_system(f'chmod 500 {TTNODE_PATH}')
    return SUCCESS


def make_service():
    """创建服务脚本"""
    _cmd = (f'[Unit]'
            f'\nDescription=ttnode'
            f'\nDocumentation=ttnode'
            f'\n'
            f'\n[Service]'
            f'\nUser={USERNAME}'
            f'\nGroup={USERNAME}'
            f'\nPIDFile={BASE_DIR}ttnode.pid'
            f'\nExecStart={START_SH}'
            f'\nRestart=on-failure'  # 失败重启
            f'\nRestartSec=5s'
            f'\n'
            f'\n[Install]'
            f'\nWantedBy=multi-user.target'
            )
    _sh = f'{TTNODE_PATH} -p {TTNODE_DATA_PATH}'
    with open(SERVICE_FILE_PATH, 'w') as _f:
        _f.write(_cmd)
    with open(START_SH, 'w') as _f:
        _f.write(_sh)

    print(f'守护进程脚本创建成功 位置: {SERVICE_FILE_PATH}')
    print(f'启动脚本创建成功 位置: {START_SH}')
    exec_system(f'chmod 755 {SERVICE_FILE_PATH} {START_SH}')
    return SUCCESS


def uninstall():
    """卸载安装"""

    is_rm_data = input_bool('是否移除数据(Y/N, 输错/默认:Yes): ', default=True)

    if not disable_service() and not remove_service:
        raise OSError('卸载服务失败')

    if is_rm_data:
        if not remove_data():
            raise OSError('移除数据失败')

    print('卸载完成!')
    return SUCCESS


def install():
    """安装ttnode"""
    add_user()
    download_ttnode()
    mount_disk(TTNODE_DATA_PATH)
    make_service()
    enable_service()


def run():
    """启动/运行"""
    return enable_service()


def main():
    """Main"""
    install()


if __name__ == '__main__':
    # main()
    make_service()
