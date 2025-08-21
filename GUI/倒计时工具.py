"""
生成一个倒计时工具：
1. 需要图形化界面，支持多个倒计时队列；
2. 可以随时增加倒计时的队列，添加倒计时可以指定一个描述和需要倒计时的时间；
3. 可以在界面上查看现有的倒计时列队和倒计时时间；
4. 可以移除倒计时队列，移除后记录在下方的历史记录中（标注移除时状态：已完成或未完成）；
5. 倒计时结束后在发送一个通知，内容为描述中的信息完成了,删除按钮变成完成按钮；
6.1. APP: 需要持久化存储，允许用户指定配置文件的存储位置（默认当前工作目录）。
6.2. WEB: 使用浏览器提供的存储功能，持久化倒计时任务和历史记录，方便刷新后不丢失记录。
7. 点击历史记录可以打开添加窗口，并填写之前的信息；

WEB额外视觉要求：
1. 倒计时完成后时间变为绿色，删除按钮变为完成按钮；
2. 历史记录：
2.1 完成状态：完成计时的历史记录为绿色，记录持续时间，开始时间，结束时间，点击完成时间；
2.2 未完成删除的历史记录为红色；记录指定持续时间（括号中记录：截止剩余时间），开始时间，结束时间，点击删除时间；
"""

import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import time
import threading
from win10toast import ToastNotifier

class CountdownItem:
    def __init__(self, description, total_seconds, index):
        self.description = description
        self.total_seconds = total_seconds
        self.remaining_seconds = total_seconds
        self.running = True
        self.index = index
        self.label = None
        self.remove_btn = None
        self.frame = None

    def format_time(self):
        hours = self.remaining_seconds // 3600
        minutes = (self.remaining_seconds % 3600) // 60
        seconds = self.remaining_seconds % 60
        return f"{self.description} - 剩余时间: {hours:02d}:{minutes:02d}:{seconds:02d}"

class CountdownApp:
    def __init__(self, root):
        self.root = root
        self.root.title("倒计时工具")
        self.root.geometry("600x400")
        
        # 配置网格布局权重
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # 标题
        title_label = tk.Label(root, text="倒计时列表", font=("SimHei", 14, "bold"))
        title_label.grid(row=0, column=0, pady=10)
        
        # 添加按钮
        add_btn = tk.Button(root, text="添加倒计时", command=self.show_add_dialog, 
                          font=("SimHei", 10))
        add_btn.grid(row=1, column=0, pady=5)
        
        # 分隔线
        separator = ttk.Separator(root, orient="horizontal")
        separator.grid(row=2, column=0, sticky="ew", pady=5)
        
        # 倒计时列表容器
        self.list_frame = tk.Frame(root)
        self.list_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=10)
        self.list_frame.grid_rowconfigure(0, weight=1)
        self.list_frame.grid_columnconfigure(0, weight=1)
        
        # 滚动条
        self.scrollbar = ttk.Scrollbar(self.list_frame)
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        
        # 列表框架
        self.countdown_frame = ttk.Frame(self.list_frame)
        self.countdown_frame.grid(row=0, column=0, sticky="nsew")
        
        self.scrollbar.config(command=self._on_scroll)
        
        # 存储倒计时项
        self.countdowns = []
        self.next_index = 0
        
        # 初始化通知器
        self.toaster = ToastNotifier()

    def _on_scroll(self, *args):
        """处理滚动事件"""
        self.countdown_frame.yview(*args)

    def show_add_dialog(self):
        """显示添加倒计时对话框"""
        # 创建自定义对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加倒计时")
        dialog.geometry("300x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 描述输入
        tk.Label(dialog, text="描述:", font=("SimHei", 10)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        desc_entry = tk.Entry(dialog, width=30)
        desc_entry.grid(row=0, column=1, padx=5, pady=5)
        desc_entry.insert(0, f"倒计时 #{self.next_index + 1}")
        
        # 时间输入
        tk.Label(dialog, text="时间:", font=("SimHei", 10)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        
        time_frame = tk.Frame(dialog)
        time_frame.grid(row=1, column=1, padx=5, pady=5)
        
        hour_entry = tk.Entry(time_frame, width=5)
        hour_entry.insert(0, "0")
        hour_entry.pack(side=tk.LEFT, padx=2)
        tk.Label(time_frame, text="时").pack(side=tk.LEFT)
        
        min_entry = tk.Entry(time_frame, width=5)
        min_entry.insert(0, "0")
        min_entry.pack(side=tk.LEFT, padx=2)
        tk.Label(time_frame, text="分").pack(side=tk.LEFT)
        
        sec_entry = tk.Entry(time_frame, width=5)
        sec_entry.insert(0, "10")
        sec_entry.pack(side=tk.LEFT, padx=2)
        tk.Label(time_frame, text="秒").pack(side=tk.LEFT)
        
        # 确认按钮
        def confirm():
            try:
                hours = int(hour_entry.get())
                minutes = int(min_entry.get())
                seconds = int(sec_entry.get())
                
                total_seconds = hours * 3600 + minutes * 60 + seconds
                
                if total_seconds <= 0:
                    messagebox.showerror("错误", "请输入有效的时间")
                    return
                
                description = desc_entry.get()
                if not description:
                    description = f"倒计时 #{self.next_index + 1}"
                
                self.add_countdown(description, total_seconds)
                dialog.destroy()
            except ValueError:
                messagebox.showerror("错误", "请输入有效的数字")
        
        confirm_btn = tk.Button(dialog, text="确认", command=confirm)
        confirm_btn.grid(row=2, column=0, pady=10)
        
        cancel_btn = tk.Button(dialog, text="取消", command=dialog.destroy)
        cancel_btn.grid(row=2, column=1, pady=10)
        
        # 居中显示
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (self.root.winfo_width() // 2) - (width // 2) + self.root.winfo_x()
        y = (self.root.winfo_height() // 2) - (height // 2) + self.root.winfo_y()
        dialog.geometry(f"+{x}+{y}")

    def add_countdown(self, description, total_seconds):
        """添加新的倒计时项"""
        # 创建倒计时项
        item = CountdownItem(description, total_seconds, self.next_index)
        self.next_index += 1
        
        # 创建UI元素
        item.frame = ttk.Frame(self.countdown_frame)
        item.frame.pack(fill=tk.X, pady=5)
        
        item.label = ttk.Label(item.frame, text=item.format_time(), font=("SimHei", 10))
        item.label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        item.remove_btn = ttk.Button(
            item.frame, 
            text="移除", 
            command=lambda idx=item.index: self.remove_countdown(idx)
        )
        item.remove_btn.pack(side=tk.RIGHT, padx=5)
        
        # 添加到列表
        self.countdowns.append(item)
        
        # 启动倒计时线程
        thread = threading.Thread(target=self.run_countdown, args=(item,), daemon=True)
        thread.start()

    def run_countdown(self, item):
        """运行倒计时"""
        while item.running and item.remaining_seconds > 0:
            time.sleep(1)
            item.remaining_seconds -= 1
            
            # 更新UI（需要在主线程中执行）
            self.root.after(0, lambda: item.label.config(text=item.format_time()))
        
        # 倒计时结束
        if item.running:
            self.root.after(0, lambda: item.label.config(
                text=f"{item.description} - 已结束", 
                foreground="red"
            ))
            # 发送通知
            self.toaster.show_toast(
                "倒计时完成",
                f"{item.description} 已经完成了！",
                duration=10,
                threaded=True
            )

    def remove_countdown(self, index):
        """移除倒计时项"""
        for i, item in enumerate(self.countdowns):
            if item.index == index:
                # 停止倒计时
                item.running = False
                # 移除UI元素
                item.frame.destroy()
                # 从列表中删除
                self.countdowns.pop(i)
                break

if __name__ == "__main__":
    root = tk.Tk()
    app = CountdownApp(root)
    root.mainloop()
    