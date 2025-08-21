dict_data = {}
with open('D:/Pycharm/nothing/城市.txt', 'r', encoding='utf8') as df:
    for kv in [d.strip().split(':') for d in df]:
        dict_data[kv[0]] = kv[1]
print(dict_data)
