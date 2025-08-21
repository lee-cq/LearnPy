"""
可以处理更多的图片类型，使之适应PhotoImage
"""

import tkinter_ as tk
from PIL import Image, ImageTk

root = tk.Tk()
img = r'Photo/1.png'
photo = Image.open(img)  # 利用Image模块打开图
tkPhoto = ImageTk.PhotoImage(photo)
# 增加背景图片

# photo = tk.PhotoImage(imgtype="jpg", file="Photo/jpg/a.jpg")
theLabel = tk.Label(root,
                    text = "我是内容,\n请你阅读",  # 内容
                    justify = tk.LEFT,  # 对齐方式
                    image = tkPhoto,  # 加入图片
                    compound = tk.CENTER,  # 关键:设置为背景图片
                    font = ("华文行楷", 20),  # 字体和字号
                    fg = "white")  # 前景色
theLabel.pack()

tk.mainloop()