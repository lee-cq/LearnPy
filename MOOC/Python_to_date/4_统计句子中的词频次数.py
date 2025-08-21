"""
    这个问题也可以通过字典来解决，
    请编写用字典解决本问题的程序，
    为便于OJ系统自动判断，程序最后输出字符串中包含的不同词的个数。
"""
import collections
s = input()
s_list = s.split('/')
#print(type(s_list))
print(s_list)
[s_list.remove(item) for item in s_list if item in ',.():;']
dict_counter = collections.Counter(s_list)
print(len(dict_counter))
