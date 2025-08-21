#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : run_mzitu3.py
@Author     : LeeCQ
@Date-Time  : 2019/12/20 13:13

"""

import sys, time, traceback
sys.path.extend(['/py'])

from HTTP.Download_Mzitu.Mzitu_3 import Mzitu2FTP, MzituRun


# def run_down2File():
#     remote = '/HH/Mzitu'
#     local = '/uFile/Mzitu'
#     os.makedirs(local, exist_ok=True)
#     cmd_ = f'curlftpfs -o auto_unmount,ftpfs_debug ftp://leecq%2Fufile-test:Fp1ta0JPi9hFgBtNgd6J2wnS0VLL08IP@box.u-file.cn{remote} {local}'
#     _r = os.popen(cmd_).read()
#     print(f'[-] os.popen-{_r}')
#     if 'Error' in _r:
#         print(_r)
#         return _r
#     try:
#         a = MzituRun(album_root=local)
#         a.save_photo2file()
#     except:
#         print(f'[{time.strftime("%H:%M:%S")}]-Error: {sys.exc_info()}')
#         traceback.print_exc()
#     finally:
#         os.popen(f'umount {local}')


if __name__ == '__main__':
    while True:
        try:
            MzituRun().update_albums_list()
            a = Mzitu2FTP(cache_root='/uFile', remote_root='/HH/Mzitu').save_photos2FTP()
            if a == 0: break
        except:
            print(f'\n\n[{time.strftime("%H:%M:%S")}]'.center(100, '*'),
                  f'\n {traceback.print_exc()}\n\n')
