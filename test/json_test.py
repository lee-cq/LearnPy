#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : json_test.py
@Author     : LeeCQ
<<<<<<< HEAD
@Date-Time  : 2019/11/29 16:39

"""
a = {
    'a': 'test_a',
    'b': 12312
}

b = '{"a": "test_a", "b": 12312}'
import json

dum_a = json.dumps(a)
loa_b = json.loads(b)

print(dum_a)
print(type(dum_a))

print(loa_b)
print(type(loa_b))
=======
@Date-Time       : 2019/11/29 16:39

"""
>>>>>>> 0f663d9cdbaca672411c54e3f484639a12f0b328
