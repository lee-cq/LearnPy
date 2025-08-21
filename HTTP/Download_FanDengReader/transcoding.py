#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : transcoding
@Author     : LeeCQ
@Date-Time  : 2020/2/21 22:35

数据转码相关的操作

"""
import json
import os
import logging
import sys
import m3u8

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(funcName)s: %(lineno)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
logger.addHandler(consle_handler)  # 添加控制台

dll_path = os.path.abspath('../../dll')
f_ffmpeg = os.path.join(dll_path, 'ffmpeg.exe')
f_ffprobe = os.path.join(dll_path, 'ffprobe.exe')

list_media_type = "mp4,mp3,avi,wav,3gp"


def _get_m3u8_uri(file):
    base = os.path.split(file)[0]
    with open(file) as f:
        file = f.read()
    return [s.uri for s in m3u8.M3U8(file, base_path=base).segments]

def _get_m3u8_duration(file):
    with open(file) as f:
        file = f.read()
    return sum([float(s.duration) for s in m3u8.M3U8(file).segments])


def _get_media_info(file) -> dict:
    """获取媒体文件的元数据"""
    if not os.path.exists(file): return {'error': -1}
    cmd = f'{f_ffprobe} -i "{file}" -v quiet -print_format json -show_format -show_streams'
    return json.loads(os.popen(cmd).read().encode('gbk' if sys.platform.lower().startswith('win') else 'utf8'))


def _get_type_name(file):
    """获取文件的拓展名"""
    info = _get_media_info(file)
    if not info.get('error'):
        return info.get('error')

    code = [s.get("codec_name") for s in info.get('streams')]
    format_ = info.get("format").get("format_name")
    if format_ in list_media_type:
        return format_


def _del_file(path):
    for dir_, dir_name, files in os.walk(path):
        for f in files:
            os.remove(os.path.join(dir_, f))
    os.removedirs(path)


def m3u8_mp4_by_copy(inp, oup):
    """视频m3u8转"""
    pass


def audio_m3u8_by_ffmpeg(in_file, out_path='', segment_time=30, ):
    """mp3 & mp4 转 m3u8 """
    if not os.path.isfile(in_file):
        raise OSError("\"in_file\"参数必须是一个文件")
    if out_path == '':
        out_path = os.path.splitext(os.path.abspath(in_file))[0]
    if os.path.exists(out_path) and os.listdir(out_path):
        raise FileExistsError('"out_path"必须是一个空文件夹...')
    os.makedirs(out_path, exist_ok=True)
    cmd = (f'{f_ffmpeg} -v warning -i {in_file} -c:a libmp3lame -b:a 128k -map 0:0 '
           f'-f segment -segment_time {segment_time} -segment_list {os.path.join(out_path, "playlist.m3u8")} '
           f'-segment_format mpegts {os.path.join(out_path, "output%03d.ts")}'
           )
    logger.debug(cmd)
    logger.info('正在转换...')
    os.popen(cmd).read()
    # ===============================================================
    # 通过输出文件夹的文件数量判断
    # =+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++=
    # out_num = float(_get_media_info(in_file).get('format').get("duration"))/segment_time
    # out_num = int(out_num)
    # if len(os.listdir(out_path)) in list(range(out_num-2, out_num+2)):
    #     logger.info('转换成功！')
    # else:
    #     logger.error('转换失败')
    #     _del_file(out_path)
    # ===============================================================
    # 通过m3u8文件的持续时长判断
    in_du = float(_get_media_info(in_file).get('format').get("duration"))
    out_du = _get_m3u8_duration(os.path.join(out_path, 'playlist.m3u8'))
    if int(in_du) in list(range(int(out_du)-1, int(out_du)+1)): # 允许误差 +-1s
        logger.info('转换成功！')
    else:
        logger.error(f'转换失败! {in_du=}, {out_du=}')
        _del_file(out_path)


def m3u8_2_file_by_ffmpeg(_m3u8, out_name):
    """m3u8文件合并"""
    if os.path.isdir(_m3u8):
        name = ''
        for _ in os.listdir(_m3u8):
            if '.m3u8' in _.lower(): name = _
        if name == '':
            raise FileNotFoundError('没有找到.m3u8文件！')
        _m3u8 = os.path.join(_m3u8, name)
    else:
        raise FileNotFoundError('给定的路径不存在！')

    segments = _get_m3u8_uri(_m3u8)
    while segments:
        try:
            sub = [segments.pop(0) for i in range(20)]
            if os.path.exists(out_name):
                sub.insert(0, out_name)

            cmd = f'{f_ffmpeg} -i "concat:{"|".join(sub)}" -acodec copy -vcodec copy --c:a libmp3lame -y {out_name}'
            logger.debug(cmd)
            os.popen(cmd).read()
        except IndexError:
            pass




if __name__ == '__main__':
    audio_m3u8_by_ffmpeg(r"C:\Users\LCQ\Desktop\新建文件夹\01.mp3")
    # m3u8_2_file_by_ffmpeg(r'C:\Users\LCQ\Desktop\新建文件夹\178', r'C:\Users\LCQ\Desktop\新建文件夹\178-new.mp3')