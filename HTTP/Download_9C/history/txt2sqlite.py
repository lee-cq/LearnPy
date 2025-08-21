#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : txt2sqlite
@Author     : LeeCQ
@Date-Time  : 2020/1/28 0:07

"""

from sqllib.SQLite import SQLiteAPI
import json, os




def type_name(type_id):
    _ = SORT[int(type_id)].get('name')
    if _:
        return _
    else:
        return 'Live'


def video():
    db.create_table(table_name='video',
                    keys="id int unique, type int, typeName varchar, name varchar, pic varchar, playurl varchar, time varchar, "
                    )

    for i in range(1, 19):
        with open(f'./data/{i}.txt', 'r')as f:
            js = json.load(f)
            _d = dict()
            _d['id'] = [_['d_id'] for _ in js]
            _d['type'] = [_['d_type'] for _ in js]
            _d['typeName'] = [type_name(_) for _ in _d['type']]
            _d['name'] = [_['d_name'] for _ in js]
            _d['pic'] = [_['d_pic'] for _ in js]
            _d['time'] = [_['d_time'] for _ in js]
            _d['playurl'] = [_['d_playurl'] for _ in js]
            print(f'开始写入：{i}')
            db.insert(table_name='video', **_d, ignore_repeat=True)
            # for j in js:
            #     db.insert(table_name='video', **j, ignore_repeat=True)
            #     print(j)


def txt():
    db.create_table(table_name='text',
                    keys="id int unique, type int, typeName varchar, name varchar, pic varchar, remarks varchar, time varchar, story varchar"
                    )
    for i in range(19, 25):
        with open(f'./data/{i}.txt', 'r')as f:
            js = json.load(f)
            _d = dict()
            _d['id'] = [_['a_id'] for _ in js]
            _d['type'] = [_['a_type'] for _ in js]
            _d['typeName'] = [type_name(_) for _ in _d['type']]
            _d['name'] = [_['a_name'] for _ in js]
            _d['pic'] = [_['a_pic'] for _ in js]
            _d['time'] = [_['a_time'] for _ in js]
            _d['remarks'] = [_['a_remarks'] for _ in js]
            print(f'开始写入：{i}')
            db.insert(table_name='text', **_d, ignore_repeat=True)


def img():
    db.create_table(table_name='image',
                    keys="id int unique, type int, typeName varchar, name varchar, pic varchar, remarks varchar, time varchar, ")
    for i in range(25, 31):
        with open(f'./data/{i}.txt', 'r')as f:
            js = json.load(f)
            _d = dict()
            _d['id'] = [_['a_id'] for _ in js]
            _d['type'] = [_['a_type'] for _ in js]
            _d['typeName'] = [type_name(_) for _ in _d['type']]
            _d['name'] = [_['a_name'] for _ in js]
            _d['pic'] = [_['a_pic'] for _ in js]
            _d['time'] = [_['a_time'] for _ in js]
            _d['remarks'] = [_['a_remarks'] for _ in js]
            print(f'开始写入：{i}')
            db.insert(table_name='image', **_d, ignore_repeat=True)


def mp3_torrent():
    db.create_table(table_name='mp3_torrent',
                    keys="id int unique, type int, typeName varchar, name varchar, pic varchar, playurl varchar, time varchar, ")
    for i in range(31, 37):
        with open(f'./data/{i}.txt', 'r')as f:
            js = json.load(f)
            _d = dict()
            _d['id'] = [_['d_id'] for _ in js]
            _d['type'] = [_['d_type'] for _ in js]
            _d['typeName'] = [type_name(_) for _ in _d['type']]
            _d['name'] = [_['d_name'] for _ in js]
            _d['pic'] = [_['d_pic'] for _ in js]
            _d['time'] = [_['d_time'] for _ in js]
            _d['playurl'] = [_['d_playurl'] for _ in js]
            print(f'开始写入：{i}')
            db.insert(table_name='mp3_torrent', **_d, ignore_repeat=True)


def live():
    db.create_table(table_name='live',
                    keys="id int unique, type int, typeName varchar, name varchar, pic varchar, m3u8 varchar, time varchar, "
                    )
    for i in range(37, 43):
        with open(f'./data/{i}.txt', 'r')as f:
            js = json.load(f)
            _d = dict()
            _d['id'] = [_['live_id'] for _ in js]
            _d['type'] = [_['live_type'] for _ in js]
            _d['name'] = [_.get('live_name') for _ in js]
            _d['pic'] = [_['live_pic'] for _ in js]
            _d['time'] = [_.get('live_time') for _ in js]
            _d['m3u8'] = [_['live_m3u8'] for _ in js]
            print(f'开始写入：{i}')
            db.insert(table_name='live', **_d, ignore_repeat=True)


def api():
    def update(_js, key, own_key):
        v = _js.get(key)
        # print(v)
        v = v if isinstance(v, (str, int, type(None), )) else json.dumps(v)
        try:
            db.insert('api', K=own_key, V=v)
        except:
            db.update('api', 'K', own_key, V=v)

    db.create_table(table_name='api',
                    keys='K varchar unique, V varchar'
                    )
    print("开始更新API")
    with open('./data/API.CEY', 'r') as f:
        js = json.load(f)
        update(js, 'version', 'version')
        update(js, 'zip', 'zip')
        update(js, 'imgapi', 'img')
        update(js, 'txtapi', 'txt')
        update(js, 'zhiboapi', 'live')


if __name__ == '__main__':
    db = SQLiteAPI('./sup/9c.db')
    video()
    txt()
    img()
    # db.drop_table('mp3_torrent')
    mp3_torrent()
    live()
    api()
