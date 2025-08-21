import tkinter as tk
from tkinter import ttk, messagebox

class ResourceCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("资源比例计算器")
        self.root.geometry("400x300")
        self.root.resizable(True, True)
        
        # 设置比例 肉:木:煤:铁 = 20:20:4:1
        self.ratios = [20, 20, 4, 1]
        self.resources = ["肉", "木", "煤", "铁"]
        
        # 创建输入框变量
        self.entries = []
        self.vars = []
        
        # 创建UI
        self.create_widgets()
        
    def create_widgets(self):
        # 添加标题
        title_label = ttk.Label(self.root, text="资源比例计算器 (20:20:4:1)", font=("SimHei", 14, "bold"))
        title_label.pack(pady=10)
        
        # 创建输入框框架
        input_frame = ttk.Frame(self.root, padding="20")
        input_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建网格布局
        for i in range(4):
            # 资源标签
            label = ttk.Label(input_frame, text=f"{self.resources[i]}:")
            label.grid(row=i, column=0, padx=5, pady=5, sticky=tk.W)
            
            # 输入框变量
            var = tk.StringVar()
            self.vars.append(var)
            
            # 输入框
            entry = ttk.Entry(input_frame, textvariable=var, width=20)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entry.bind("<FocusOut>", lambda e, idx=i: self.calculate(idx))
            entry.bind("<Return>", lambda e, idx=i: self.calculate(idx))
            self.entries.append(entry)
        
        # 添加说明标签
        note_label = ttk.Label(
            self.root, 
            text="提示: 在任意输入框中输入数值后按回车或点击其他地方，\n其他资源将自动按比例计算", 
            foreground="gray"
        )
        note_label.pack(pady=10)
        
        # 添加重置按钮
        reset_btn = ttk.Button(self.root, text="重置", command=self.reset_fields)
        reset_btn.pack(pady=10)
    
    def calculate(self, index):
        """根据输入的资源值计算其他资源的值"""
        try:
            # 获取输入的值
            input_value = self.vars[index].get().strip()
            if not input_value:  # 如果输入为空，不计算
                return
                
            value = float(input_value)
            
            # 计算基准值
            base = value / self.ratios[index]
            
            # 计算并更新其他资源的值
            for i in range(4):
                if i != index:  # 不更新当前输入的框
                    # 根据比例计算并四舍五入保留两位小数
                    calculated = round(base * self.ratios[i], 2)
                    # 去除末尾的.00
                    if calculated.is_integer():
                        calculated = int(calculated)
                    self.vars[i].set(str(calculated))
                    
        except ValueError:
            messagebox.showerror("输入错误", "请输入有效的数字")
            self.vars[index].set("")
    
    def reset_fields(self):
        """重置所有输入框"""
        for var in self.vars:
            var.set("")

if __name__ == "__main__":
    root = tk.Tk()
    # 确保中文显示正常
    app = ResourceCalculator(root)
    root.mainloop()
