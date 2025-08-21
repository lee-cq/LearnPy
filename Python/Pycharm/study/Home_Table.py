# 根桌面 列表

def home(name: object) -> object:
    """

    :rtype: object
    """
    print('=' * 50)
    print('={}='.format(' ' * 48))
    print('={}='.format('学生信息管理系统'.center(40)))
    print('={}='.format(' ' * 48))
    print('={}='.format('-' * 48))
    print('={}='.format('A:显示\tB:新建学籍'.center(40)))
    print('=' * 50)
    print('={}='.format(name.center(50-len(name))))
    print('=' * 50)
    return

# 初始化表
def updata():
    """
    :rtype: object
    """
    print('=' * 50)
    print('={}='.format(' ' * 48))
    print('={}='.format('初始化'.center(45)))
    print('={}='.format(' ' * 48))
    print('-' * 50)
    print('={}='.format('A:新建项目\tB:使用默认项目'.center(38)))
    print('=' * 50)


