"""
1. 固定项目有：
    第一列：建一、建二、盾兵、矛兵、射手、科技、捐献
    第二列：行军一、行军二、行军三、行军四、行军五
2. 这些项目显示在浮窗中，大小需要保证99时59分59秒的长度能够正确显示，浮窗透明，倒计时未到期的项目行显示绿色；到期后项目行显示红色，浮动在所有窗口的前面；
3. 不需要保存配置；
4. 程序通过托盘运行在后台，通过托盘图标可以打开配置剩余时间的界面；
5. 设置时间的界面每个项目后面分别允许输入时，分，秒，并通过应用按钮应用并更新该项目的倒计时，更新后的配置时间显示在对应的输入框中。
6. 使用快捷键 Ctrl+Shift+Q 控制浮窗的显示与关闭，允许在设置中更改快捷键，整合在倒计时配置界面；
7. 使用快捷键 Ctrl+Shift+S 快速打开设置窗口，允许在设置中更改快捷键，整合在倒计时配置界面；

pip install pystray pillow

"""
import tkinter as tk
from tkinter import ttk, messagebox
import pystray
from pystray import MenuItem as item
from PIL import Image, ImageDraw
import datetime
import time
import threading
import re

class ProjectCountdownApp:
    def __init__(self):
        # 固定项目列表 - 不保存配置
        self.projects = {
            "建一": None,
            "建二": None,
            "盾兵": None,
            "矛兵": None,
            "射手": None,
            "科技": None,
            "捐献": None,
            "行军一": None,
            "行军二": None,
            "行军三": None,
            "行军四": None,
            "行军五": None
        }
        
        # 存储设置的原始时间（小时、分钟、秒）
        self.original_times = {project: (0, 0, 0) for project in self.projects.keys()}
        
        # 快捷键配置
        self.hotkeys = {
            'toggle_overlay': '<Control-Shift-KeyPress-Q>',
            'open_settings': '<Control-Shift-KeyPress-S>'
        }
        
        # 创建主窗口（隐藏）
        self.root = tk.Tk()
        self.root.withdraw()  # 隐藏主窗口
        
        # 绑定快捷键
        self.bind_hotkeys()
        
        # 创建浮窗
        self.create_overlay_window()
        
        # 创建系统托盘
        self.create_system_tray()
        
        # 启动倒计时更新线程
        self.update_thread = threading.Thread(target=self.update_countdowns, daemon=True)
        self.update_thread.start()
    
    def bind_hotkeys(self):
        """绑定快捷键"""
        self.root.bind(self.hotkeys['toggle_overlay'], lambda e: self.toggle_overlay(None, None))
        self.root.bind(self.hotkeys['open_settings'], lambda e: self.open_config_window())
    
    def create_overlay_window(self):
        """创建透明浮窗，确保能显示99时59分59秒的长度"""
        self.overlay = tk.Toplevel(self.root)
        self.overlay.overrideredirect(True)  # 无边框
        self.overlay.attributes('-alpha', 0.8)  # 透明度
        self.overlay.attributes('-topmost', True)  # 始终在最前面
        self.overlay.configure(bg='black')
        
        # 创建两列布局
        self.frame1 = tk.Frame(self.overlay, bg='black')
        self.frame1.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.frame2 = tk.Frame(self.overlay, bg='black')
        self.frame2.pack(side=tk.LEFT, padx=5, pady=5)
        
        # 项目标签字典
        self.labels = {}
        
        # 第一列项目
        column1 = ["建一", "建二", "盾兵", "矛兵", "射手", "科技", "捐献"]
        for i, project in enumerate(column1):
            # 项目名称和时间在同一行显示
            frame = tk.Frame(self.frame1, bg='black')
            frame.grid(row=i, column=0, sticky='w', pady=2)
            
            label = tk.Label(frame, text=f"{project}: ", bg='black', 
                           fg='white', font=('SimHei', 10, 'bold'))
            label.pack(side=tk.LEFT)
            
            # 确保能显示"99时59分59秒"这样的最长格式
            time_label = tk.Label(frame, text="未设置", bg='black', 
                               fg='gray', font=('SimHei', 10), width=12)
            time_label.pack(side=tk.LEFT)
            
            self.labels[project] = frame, time_label  # 保存整个行框架和时间标签
        
        # 第二列项目
        column2 = ["行军一", "行军二", "行军三", "行军四", "行军五"]
        for i, project in enumerate(column2):
            # 项目名称和时间在同一行显示
            frame = tk.Frame(self.frame2, bg='black')
            frame.grid(row=i, column=0, sticky='w', pady=2)
            
            label = tk.Label(frame, text=f"{project}: ", bg='black', 
                           fg='white', font=('SimHei', 10, 'bold'))
            label.pack(side=tk.LEFT)
            
            # 确保能显示"99时59分59秒"这样的最长格式
            time_label = tk.Label(frame, text="未设置", bg='black', 
                               fg='gray', font=('SimHei', 10), width=12)
            time_label.pack(side=tk.LEFT)
            
            self.labels[project] = frame, time_label  # 保存整个行框架和时间标签
        
        # 调整窗口大小
        self.overlay.update_idletasks()
        width = self.overlay.winfo_width()
        height = self.overlay.winfo_height()
        self.overlay.geometry(f"{width}x{height}+100+100")  # 初始位置
        
        # 允许拖动窗口
        self.overlay.bind("<Button-1>", self.start_drag)
        self.overlay.bind("<B1-Motion>", self.on_drag)
    
    def start_drag(self, event):
        """开始拖动窗口"""
        self.x = event.x
        self.y = event.y
    
    def on_drag(self, event):
        """拖动窗口时更新位置"""
        x = self.overlay.winfo_x() + event.x - self.x
        y = self.overlay.winfo_y() + event.y - self.y
        self.overlay.geometry(f"+{x}+{y}")
    
    def create_system_tray(self):
        """创建系统托盘图标和菜单"""
        # 创建一个简单的图标
        image = Image.new('RGB', (64, 64), color='blue')
        draw = ImageDraw.Draw(image)
        draw.text((10, 20), "倒", font_size=20, fill='white')
        
        # 创建菜单
        menu = (
            item('显示/隐藏', self.toggle_overlay),
            item('设置倒计时', self.open_config_window),
            item('退出', self.exit_app)
        )
        
        # 创建托盘图标
        self.tray = pystray.Icon("project_countdown", image, "项目倒计时", menu)
        
        # 在单独线程中运行托盘
        threading.Thread(target=self.tray.run, daemon=True).start()
    
    def toggle_overlay(self, icon, item):
        """显示或隐藏浮窗"""
        if self.overlay.winfo_viewable():
            self.overlay.withdraw()
        else:
            self.overlay.deiconify()
    
    def open_config_window(self, icon=None, item=None):
        """打开配置倒计时的窗口，整合了快捷键设置"""
        # 确保浮窗可见
        self.overlay.deiconify()
        
        # 创建配置窗口
        config_window = tk.Toplevel(self.overlay)
        config_window.title("设置倒计时与快捷键")
        config_window.geometry("700x600")
        config_window.attributes('-topmost', True)
        
        # 创建带滚动条的主框架
        main_frame = ttk.Frame(config_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建笔记本控件（标签页）
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # 倒计时设置标签页
        countdown_frame = ttk.Frame(notebook)
        notebook.add(countdown_frame, text="倒计时设置")
        
        # 快捷键设置标签页
        hotkey_frame = ttk.Frame(notebook)
        notebook.add(hotkey_frame, text="快捷键设置")
        
        # ============== 倒计时设置标签页内容 ==============
        # 创建画布和滚动条
        canvas = tk.Canvas(countdown_frame)
        scrollbar = ttk.Scrollbar(countdown_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 存储输入框引用
        self.time_entries = {}
        
        # 添加所有项目的输入框
        for i, project in enumerate(self.projects.keys()):
            # 创建行框架
            row_frame = ttk.Frame(scrollable_frame)
            row_frame.grid(row=i, column=0, padx=5, pady=5, sticky="ew")
            
            # 项目名称
            ttk.Label(row_frame, text=project, width=10).grid(row=0, column=0, padx=5)
            
            # 小时输入
            hour_entry = ttk.Entry(row_frame, width=5)
            hour_entry.grid(row=0, column=1, padx=2)
            ttk.Label(row_frame, text="时").grid(row=0, column=2)
            
            # 分钟输入
            min_entry = ttk.Entry(row_frame, width=5)
            min_entry.grid(row=0, column=3, padx=2)
            ttk.Label(row_frame, text="分").grid(row=0, column=4)
            
            # 秒输入
            sec_entry = ttk.Entry(row_frame, width=5)
            sec_entry.grid(row=0, column=5, padx=2)
            ttk.Label(row_frame, text="秒").grid(row=0, column=6)
            
            # 应用按钮
            apply_btn = ttk.Button(row_frame, text="应用", 
                                 command=lambda p=project, h=hour_entry, m=min_entry, s=sec_entry: 
                                 self.apply_time(p, h, m, s))
            apply_btn.grid(row=0, column=7, padx=10)
            
            # 清除按钮
            clear_btn = ttk.Button(row_frame, text="清除",
                                 command=lambda p=project, h=hour_entry, m=min_entry, s=sec_entry: 
                                 self.clear_time(p, h, m, s))
            clear_btn.grid(row=0, column=8, padx=5)
            
            # 保存输入框引用
            self.time_entries[project] = (hour_entry, min_entry, sec_entry)
            
            # 填充已设置的时间
            hours, mins, secs = self.original_times[project]
            if hours > 0:
                hour_entry.insert(0, str(hours))
            if mins > 0:
                min_entry.insert(0, str(mins))
            if secs > 0:
                sec_entry.insert(0, str(secs))
        
        # 调整列宽
        scrollable_frame.columnconfigure(0, weight=1)
        
        # ============== 快捷键设置标签页内容 ==============
        # 当前快捷键说明
        ttk.Label(hotkey_frame, text="请使用Ctrl、Shift、Alt和字母键组合", font=('SimHei', 10, 'bold')).pack(pady=20)
        
        # 显示/隐藏浮窗快捷键设置
        frame1 = ttk.Frame(hotkey_frame)
        frame1.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(frame1, text="显示/隐藏浮窗:", width=20).pack(side=tk.LEFT)
        current_toggle = self.format_hotkey(self.hotkeys['toggle_overlay'])
        self.toggle_hotkey_var = tk.StringVar(value=current_toggle)
        ttk.Entry(frame1, textvariable=self.toggle_hotkey_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(frame1, text="应用", command=lambda: self.update_hotkey('toggle_overlay', self.toggle_hotkey_var.get())).pack(side=tk.LEFT, padx=5)
        
        # 打开设置窗口快捷键设置
        frame2 = ttk.Frame(hotkey_frame)
        frame2.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(frame2, text="打开设置窗口:", width=20).pack(side=tk.LEFT)
        current_settings = self.format_hotkey(self.hotkeys['open_settings'])
        self.settings_hotkey_var = tk.StringVar(value=current_settings)
        ttk.Entry(frame2, textvariable=self.settings_hotkey_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(frame2, text="应用", command=lambda: self.update_hotkey('open_settings', self.settings_hotkey_var.get())).pack(side=tk.LEFT, padx=5)
        
        # 说明文本
        ttk.Label(hotkey_frame, text="示例: Ctrl+Shift+Q 或 Ctrl+S", foreground="gray").pack(pady=20)
        
        # 添加分隔线
        ttk.Separator(hotkey_frame, orient='horizontal').pack(fill=tk.X, padx=20, pady=10)
        
        # 快捷键说明
        ttk.Label(hotkey_frame, text="快捷键说明:", font=('SimHei', 10, 'bold')).pack(anchor=tk.W, padx=20, pady=10)
        
        hotkey_desc = [
            "显示/隐藏浮窗: 快速切换倒计时窗口的显示与隐藏",
            "打开设置窗口: 直接打开本配置界面"
        ]
        
        for desc in hotkey_desc:
            ttk.Label(hotkey_frame, text=desc).pack(anchor=tk.W, padx=40, pady=5)
    
    def format_hotkey(self, hotkey_str):
        """将Tkinter格式的快捷键转换为易读格式"""
        # 移除<和>
        hotkey_str = hotkey_str.strip('<>')
        # 替换KeyPress-为''
        hotkey_str = hotkey_str.replace('KeyPress-', '')
        # 替换-为+
        return hotkey_str.replace('-', '+')
    
    def parse_hotkey(self, hotkey_str):
        """将用户输入的快捷键转换为Tkinter格式"""
        # 验证输入格式
        if not re.match(r'^(Ctrl\+|Shift\+|Alt\+)*[A-Za-z]$', hotkey_str):
            return None
            
        # 替换+为-
        hotkey_str = hotkey_str.replace('+', '-')
        # 添加KeyPress-前缀到最后一个字母
        parts = hotkey_str.split('-')
        if len(parts) > 0 and parts[-1].isalpha():
            parts[-1] = f'KeyPress-{parts[-1]}'
        hotkey_str = '-'.join(parts)
        # 添加<>
        return f'<{hotkey_str}>'
    
    def update_hotkey(self, action, new_hotkey):
        """更新快捷键设置"""
        # 解析新快捷键
        parsed_hotkey = self.parse_hotkey(new_hotkey)
        if not parsed_hotkey:
            messagebox.showerror("输入错误", "请输入有效的快捷键格式，例如: Ctrl+Shift+Q")
            return
        
        # 解绑旧快捷键
        self.root.unbind(self.hotkeys[action])
        
        # 绑定新快捷键
        try:
            self.root.bind(parsed_hotkey, 
                          lambda e, a=action: self.handle_hotkey_action(a))
            # 更新存储的快捷键
            self.hotkeys[action] = parsed_hotkey
            messagebox.showinfo("成功", "快捷键已更新")
        except tk.TclError:
            messagebox.showerror("错误", "无效的快捷键组合")
            # 重新绑定旧快捷键
            self.root.bind(self.hotkeys[action], 
                          lambda e, a=action: self.handle_hotkey_action(a))
    
    def handle_hotkey_action(self, action):
        """处理快捷键对应的操作"""
        if action == 'toggle_overlay':
            self.toggle_overlay(None, None)
        elif action == 'open_settings':
            self.open_config_window()
    
    def apply_time(self, project, hour_entry, min_entry, sec_entry):
        """应用设置的时间，并在输入框中保留设置值"""
        try:
            # 获取输入值，默认为0
            hours = int(hour_entry.get() or 0)
            mins = int(min_entry.get() or 0)
            secs = int(sec_entry.get() or 0)
            
            # 验证输入
            if hours < 0 or hours > 99 or mins < 0 or mins >= 60 or secs < 0 or secs >= 60:
                messagebox.showerror("输入错误", "请输入有效的时间值！\n小时0-99，分钟和秒0-59")
                return
            
            # 计算总秒数
            total_seconds = hours * 3600 + mins * 60 + secs
            
            if total_seconds <= 0:
                messagebox.showinfo("提示", "时间必须大于0")
                return
            
            # 设置结束时间
            end_time = datetime.datetime.now() + datetime.timedelta(seconds=total_seconds)
            self.projects[project] = end_time
            
            # 保存原始设置的时间
            self.original_times[project] = (hours, mins, secs)
            
            # 更新输入框显示
            hour_entry.delete(0, tk.END)
            min_entry.delete(0, tk.END)
            sec_entry.delete(0, tk.END)
            hour_entry.insert(0, str(hours))
            min_entry.insert(0, str(mins))
            sec_entry.insert(0, str(secs))
            
        except ValueError:
            messagebox.showerror("输入错误", "请输入有效的数字")
    
    def clear_time(self, project, hour_entry, min_entry, sec_entry):
        """清除项目的倒计时，并清空输入框"""
        self.projects[project] = None
        self.original_times[project] = (0, 0, 0)
        
        # 清除输入框
        hour_entry.delete(0, tk.END)
        min_entry.delete(0, tk.END)
        sec_entry.delete(0, tk.END)
    
    def calculate_remaining_seconds(self, project):
        """计算剩余秒数"""
        end_time = self.projects.get(project)
        if end_time is None:
            return None
            
        now = datetime.datetime.now()
        if end_time < now:
            return 0
            
        delta = end_time - now
        return int(delta.total_seconds())
    
    def format_time(self, seconds):
        """将秒数格式化为天:时:分:秒，确保能显示99时59分59秒"""
        if seconds is None:
            return "未设置"
        if seconds <= 0:
            return "已到期"
            
        days = seconds // 86400  # 86400秒 = 1天
        seconds %= 86400
        
        hours = seconds // 3600
        seconds %= 3600
        
        mins = seconds // 60
        secs = seconds % 60
        
        if days > 0:
            return f"{days}天{hours}时{mins}分{secs}秒"
        else:
            # 确保小时显示两位数字，以匹配99时59分59秒的格式
            return f"{hours:02d}时{mins:02d}分{secs:02d}秒"
    
    def update_countdowns(self):
        """更新所有项目的倒计时显示，每秒更新一次"""
        while True:
            for project, (row_frame, time_label) in self.labels.items():
                seconds = self.calculate_remaining_seconds(project)
                time_str = self.format_time(seconds)
                
                # 设置颜色：未到期绿色，到期红色，未设置灰色
                if seconds is None:
                    color = "gray"
                    bg_color = "black"
                elif seconds > 0:
                    color = "green"
                    bg_color = "black"
                else:
                    color = "red"
                    bg_color = "black"
                
                # 更新整行的背景色和文字颜色
                self.overlay.after(0, lambda rf=row_frame, bg=bg_color: 
                                 rf.configure(bg=bg))
                self.overlay.after(0, lambda tl=time_label, t=time_str, c=color: 
                                 tl.config(text=t, fg=c))
            
            time.sleep(1)  # 每秒更新一次
    
    def exit_app(self, icon, item):
        """退出应用程序"""
        self.tray.stop()
        self.overlay.destroy()
        self.root.destroy()
        # 强制退出所有线程
        import os
        os._exit(0)

if __name__ == "__main__":
    # 确保中文显示正常
    app = ProjectCountdownApp()
    app.root.mainloop()
    