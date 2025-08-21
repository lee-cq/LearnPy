a = [0]
b = [0]
with open("D:\Code\Python\Pycharm\查重\zhuxuejin.txt", "r", encoding="gbk") as fi:
    for x in fi:

        x.strip()
    #    print(x)
        type(x)
        a.append(x)
    a.pop(0)

for i in a:
    print(i)
    i = i.strip("\n")
    i = i.split("，")
    print(type(i))
    for y in i:
        b.append(y)
b.pop(0)
print(b)

"""
        for di in x:

            di = di.split("，")
            print(di)
            a.append(di)
a.pop(0)
print(a)
"""