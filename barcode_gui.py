#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
条码生成器 - 图形界面版本
支持 Windows / macOS / Linux
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# 尝试导入 PIL，如果失败给出友好提示
try:
    from PIL import Image, ImageTk
except ImportError:
    print("错误: 未找到 PIL 库。请运行: pip install Pillow")
    sys.exit(1)

from barcode_generator import generate_barcode, SUPPORTED_FORMATS


class BarcodeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("条码生成器")
        self.root.geometry("600x700")
        self.root.resizable(True, True)
        
        # 设置窗口图标（如果存在）
        try:
            if sys.platform == 'win32' and os.path.exists('icon.ico'):
                self.root.iconbitmap('icon.ico')
        except:
            pass
        
        # 当前生成的图片路径
        self.current_image_path = None
        
        self._create_widgets()
    
    def _create_widgets(self):
        # 标题
        title_label = tk.Label(self.root, text="条码生成器", font=("Microsoft YaHei", 20, "bold"))
        title_label.pack(pady=20)
        
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 条码内容
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(content_frame, text="条码内容:", font=("Microsoft YaHei", 11)).pack(anchor=tk.W)
        self.data_entry = ttk.Entry(content_frame, font=("Microsoft YaHei", 12))
        self.data_entry.pack(fill=tk.X, pady=5)
        self.data_entry.insert(0, "Hello World")
        
        # 条码格式
        format_frame = ttk.Frame(main_frame)
        format_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(format_frame, text="条码格式:", font=("Microsoft YaHei", 11)).pack(anchor=tk.W)
        self.format_var = tk.StringVar(value="code128")
        format_combo = ttk.Combobox(format_frame, textvariable=self.format_var, 
                                    values=list(SUPPORTED_FORMATS.keys()),
                                    font=("Microsoft YaHei", 11), state="readonly")
        format_combo.pack(fill=tk.X, pady=5)
        
        # 选项
        options_frame = ttk.LabelFrame(main_frame, text="选项", padding="10")
        options_frame.pack(fill=tk.X, pady=10)
        
        self.show_text_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="显示条码下方文本", variable=self.show_text_var).pack(anchor=tk.W)
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=15)
        
        generate_btn = ttk.Button(button_frame, text="生成条码", command=self.generate)
        generate_btn.pack(side=tk.LEFT, padx=5)
        
        save_btn = ttk.Button(button_frame, text="另存为...", command=self.save_as)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = ttk.Button(button_frame, text="清空", command=self.clear)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # 预览区域
        preview_frame = ttk.LabelFrame(main_frame, text="预览", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.preview_label = tk.Label(preview_frame, text="点击「生成条码」查看预览", 
                                      font=("Microsoft YaHei", 12), fg="gray")
        self.preview_label.pack(expand=True)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def generate(self):
        """生成条码"""
        data = self.data_entry.get().strip()
        if not data:
            messagebox.showwarning("警告", "请输入条码内容！")
            return
        
        format_type = self.format_var.get()
        show_text = self.show_text_var.get()
        
        try:
            self.status_var.set("正在生成...")
            self.root.update()
            
            # 生成临时文件
            temp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp")
            os.makedirs(temp_dir, exist_ok=True)
            
            temp_path = generate_barcode(
                data=data,
                format_type=format_type,
                output_path=temp_dir,
                filename="preview",
                show_text=show_text
            )
            
            self.current_image_path = temp_path
            
            # 显示预览
            self._show_preview(temp_path)
            
            self.status_var.set(f"生成成功: {os.path.basename(temp_path)}")
            
        except Exception as e:
            messagebox.showerror("错误", str(e))
            self.status_var.set("生成失败")
    
    def _show_preview(self, image_path):
        """显示预览图片"""
        try:
            # 打开图片
            image = Image.open(image_path)
            
            # 调整大小以适应预览区域
            preview_width = 500
            ratio = preview_width / image.width
            preview_height = int(image.height * ratio)
            
            # 使用合适的 resampling 方法（兼容不同 Pillow 版本）
            try:
                resample = Image.Resampling.LANCZOS
            except AttributeError:
                resample = Image.ANTIALIAS
                
            image = image.resize((preview_width, preview_height), resample)
            
            # 转换为 tkinter 可用的格式
            photo = ImageTk.PhotoImage(image)
            
            # 更新预览标签
            self.preview_label.config(image=photo, text="")
            self.preview_label.image = photo  # 保持引用
        except Exception as e:
            messagebox.showerror("预览错误", f"无法显示预览: {e}")
    
    def save_as(self):
        """另存为"""
        if not self.current_image_path or not os.path.exists(self.current_image_path):
            messagebox.showwarning("警告", "请先生成条码！")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG 图片", "*.png"), ("所有文件", "*.*")],
            initialfile=f"barcode_{self.data_entry.get().strip()[:20]}"
        )
        
        if file_path:
            import shutil
            shutil.copy(self.current_image_path, file_path)
            messagebox.showinfo("成功", f"条码已保存到:\n{file_path}")
            self.status_var.set(f"已保存: {file_path}")
    
    def clear(self):
        """清空输入"""
        self.data_entry.delete(0, tk.END)
        self.preview_label.config(image="", text="点击「生成条码」查看预览", fg="gray")
        self.current_image_path = None
        self.status_var.set("就绪")


def main():
    root = tk.Tk()
    
    # 设置 DPI 感知（Windows）
    if sys.platform == 'win32':
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass
    
    # 设置样式
    style = ttk.Style()
    style.theme_use('clam')
    
    app = BarcodeApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
