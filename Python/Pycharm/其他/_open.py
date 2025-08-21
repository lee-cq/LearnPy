# noinspection PyUnresolvedReferences
def open_():
    file = open( 'D:/practice/测试.txt', encoding='utf8' ).readlines( )
    for x in [0,1,2,3]:
        qingdan = list(file[x])
        print(qingdan)



open_()