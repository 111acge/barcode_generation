#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
条码生成器 - 交互式菜单版本
支持 Windows / macOS / Linux

直接运行: python main.py
然后按菜单提示进行操作
"""

import os
import sys

# 设置 Windows 控制台编码以支持中文显示
if sys.platform == 'win32':
    import ctypes
    kernel32 = ctypes.windll.kernel32
    kernel32.SetConsoleMode(kernel32.GetStdHandle(-10), 7)
    os.system('chcp 65001 >nul 2>&1')

# 导入条码生成模块
from barcode_generator import generate_barcode, SUPPORTED_FORMATS, list_supported_formats


def clear_screen():
    """清屏"""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """打印标题"""
    print("\n" + "=" * 50)
    print("           条码生成器")
    print("=" * 50)


def print_menu():
    """打印主菜单"""
    print_header()
    print("\n请选择操作：")
    print("-" * 50)
    print("  1. 启动图形界面 (GUI)")
    print("  2. 命令行生成条码")
    print("  3. 查看支持的条码格式")
    print("  4. 清理临时文件")
    print("  0. 退出程序")
    print("-" * 50)


def select_format():
    """选择条码格式"""
    formats = list(SUPPORTED_FORMATS.keys())
    
    print("\n支持的条码格式：")
    print("-" * 50)
    for i, fmt in enumerate(formats, 1):
        print(f"  {i:2}. {fmt}")
    print("-" * 50)
    
    while True:
        choice = input(f"\n请选择格式 (1-{len(formats)}, 默认: 1): ").strip()
        
        if choice == "":
            return formats[0]  # 默认 code128
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(formats):
                return formats[index]
            else:
                print(f"请输入 1-{len(formats)} 之间的数字")
        except ValueError:
            print("请输入数字")


def cli_generate():
    """命令行生成条码"""
    clear_screen()
    print_header()
    print("\n命令行生成条码")
    print("-" * 50)
    
    # 获取条码内容
    while True:
        data = input("\n请输入条码内容: ").strip()
        if data:
            break
        print("条码内容不能为空！")
    
    # 选择格式
    format_type = select_format()
    print(f"已选择格式: {format_type}")
    
    # 输出目录
    output_dir = input("\n输出目录 (默认: output): ").strip()
    if not output_dir:
        output_dir = "output"
    
    # 文件名
    filename = input("文件名 (默认: barcode): ").strip()
    if not filename:
        filename = "barcode"
    
    # 是否显示文本
    show_text_input = input("显示条码下方文本? (y/n, 默认: y): ").strip().lower()
    show_text = show_text_input != "n"
    
    # 生成条码
    print("\n正在生成条码...")
    try:
        saved_path = generate_barcode(
            data=data,
            format_type=format_type,
            output_path=output_dir,
            filename=filename,
            show_text=show_text
        )
        print(f"\n条码生成成功！")
        print(f"保存路径: {saved_path}")
    except ValueError as e:
        print(f"\n错误: {e}")
    
    input("\n按回车键返回主菜单...")


def clean_temp_files():
    """清理临时文件"""
    clear_screen()
    print_header()
    print("\n清理临时文件")
    print("-" * 50)
    
    temp_dir = "temp"
    if os.path.exists(temp_dir):
        count = 0
        for f in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, f)
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    count += 1
            except Exception as e:
                print(f"删除失败: {f} ({e})")
        print(f"已清理 {count} 个临时文件")
    else:
        print("临时目录不存在")
    
    input("\n按回车键返回主菜单...")


def main():
    """主函数"""
    while True:
        clear_screen()
        print_menu()
        
        choice = input("\n请输入选项 (0-4): ").strip()
        
        if choice == "1":
            # 启动图形界面
            print("\n正在启动图形界面...")
            try:
                from barcode_gui import main as gui_main
                gui_main()
            except ImportError as e:
                print(f"无法启动图形界面: {e}")
                print("请确保已安装依赖: pip install -r requirements.txt")
                input("\n按回车键继续...")
                
        elif choice == "2":
            # 命令行生成
            cli_generate()
            
        elif choice == "3":
            # 查看支持的格式
            clear_screen()
            print_header()
            list_supported_formats()
            input("\n按回车键返回主菜单...")
            
        elif choice == "4":
            # 清理临时文件
            clean_temp_files()
            
        elif choice == "0":
            # 退出
            print("\n感谢使用，再见！\n")
            sys.exit(0)
            
        else:
            print("\n无效选项，请重新输入")
            input("\n按回车键继续...")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断，再见！\n")
        sys.exit(0)
