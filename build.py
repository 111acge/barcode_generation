#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
条码生成器打包脚本
支持 Windows / macOS / Linux

使用方法:
    python build.py

功能:
    1. 检查依赖
    2. 安装 PyInstaller（如未安装）
    3. 打包为独立的可执行文件
    4. Windows 平台会生成两个版本：
       - 条码生成器.exe      (带控制台，交互式菜单)
       - 条码生成器_GUI.exe  (无控制台，纯图形界面)
"""

import os
import sys
import subprocess
import shutil


def run_command(cmd_list, description=""):
    """运行命令并返回结果（使用列表格式避免命令注入）"""
    if description:
        print(f"\n{description}")
    print(f">>> {' '.join(cmd_list)}")
    
    result = subprocess.run(cmd_list, capture_output=False, text=True)
    return result.returncode == 0


def check_dependency(module_name, package_name=None):
    """检查 Python 模块是否已安装"""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"  ✓ {package_name} 已安装")
        return True
    except ImportError:
        print(f"  ✗ {package_name} 未安装")
        return False


def install_package(package_name):
    """安装 Python 包"""
    print(f"\n正在安装 {package_name}...")
    return run_command([sys.executable, "-m", "pip", "install", package_name, "-q"],
                       f"安装 {package_name}")


def clean_build_dirs():
    """清理构建目录"""
    print("\n清理构建目录...")
    dirs_to_remove = ['build', '__pycache__', '.pytest_cache']
    
    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            try:
                shutil.rmtree(dir_name)
                print(f"  已删除: {dir_name}")
            except Exception as e:
                print(f"  无法删除 {dir_name}: {e}")
    
    # 清理 dist 目录中旧的可执行文件，但保留目录本身
    dist_dir = 'dist'
    if os.path.exists(dist_dir):
        for f in os.listdir(dist_dir):
            file_path = os.path.join(dist_dir, f)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.remove(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
                print(f"  已清理 dist/{f}")
            except Exception as e:
                print(f"  无法清理 dist/{f}: {e}")


def pyinstaller_exists():
    """检查 PyInstaller 是否可用"""
    try:
        subprocess.run([sys.executable, "-m", "PyInstaller", "--version"],
                       capture_output=True, check=True)
        return True
    except Exception:
        return False


def build_console_app():
    """打包控制台版本（交互式菜单）"""
    print("\n" + "=" * 60)
    print("正在打包控制台版本（带交互式菜单）...")
    print("=" * 60)
    
    name = "条码生成器"
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", name,
        "--onefile",
        "--add-data", f"requirements.txt{os.pathsep}.",
        "--hidden-import", "barcode",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "PIL.ImageTk",
        "main.py"
    ]
    
    return run_command(cmd, "PyInstaller 控制台版本")


def build_gui_app():
    """打包 GUI 版本（无控制台窗口）"""
    print("\n" + "=" * 60)
    print("正在打包 GUI 版本（纯图形界面）...")
    print("=" * 60)
    
    name = "条码生成器_GUI"
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", name,
        "--onefile",
        "--windowed",
        "--add-data", f"requirements.txt{os.pathsep}.",
        "--hidden-import", "barcode",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "PIL.ImageTk",
        "barcode_gui.py"
    ]
    
    return run_command(cmd, "PyInstaller GUI 版本")


def main():
    """主函数"""
    print("=" * 60)
    print("       条码生成器打包工具")
    print("=" * 60)
    
    # 检查 Python 版本
    print(f"\nPython 版本: {sys.version}")
    if sys.version_info < (3, 7):
        print("错误: 需要 Python 3.7 或更高版本")
        sys.exit(1)
    
    # 检查必要依赖
    print("\n检查依赖...")
    deps = [
        ('barcode', 'python-barcode'),
        ('PIL', 'Pillow'),
        ('tkinter', 'tkinter'),
    ]
    
    all_installed = True
    for module, package in deps:
        if not check_dependency(module, package):
            all_installed = False
    
    if not all_installed:
        print("\n正在安装缺失的依赖...")
        run_command([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                    "安装依赖")
    
    # 检查 PyInstaller
    if not pyinstaller_exists():
        print("\n安装 PyInstaller...")
        install_package('pyinstaller')
    
    # 清理旧构建
    clean_build_dirs()
    
    # 执行打包
    console_success = build_console_app()
    gui_success = build_gui_app()
    
    # 显示结果
    print("\n" + "=" * 60)
    if console_success and gui_success:
        print("打包成功！")
    elif console_success or gui_success:
        print("部分打包成功")
    else:
        print("打包失败")
    print("=" * 60)
    
    dist_dir = os.path.abspath('dist')
    print(f"\n输出目录: {dist_dir}")
    
    if os.path.exists(dist_dir):
        files = [f for f in os.listdir(dist_dir) if os.path.isfile(os.path.join(dist_dir, f))]
        if files:
            print("\n生成的文件:")
            for f in files:
                file_path = os.path.join(dist_dir, f)
                size = os.path.getsize(file_path)
                size_mb = size / (1024 * 1024)
                print(f"  - {f} ({size_mb:.2f} MB)")
    
    print("\n使用说明:")
    if sys.platform == 'win32':
        print("  - 条码生成器.exe: 带控制台的交互式版本")
        print("  - 条码生成器_GUI.exe: 纯图形界面版本（无控制台）")
    else:
        print(f"  当前系统为 {sys.platform}，生成的可执行文件仅适用于当前系统。")
        print("  如需 Windows .exe，请在 Windows 电脑上运行本脚本。")
    
    if not (console_success and gui_success):
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n操作被取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n错误: {e}")
        sys.exit(1)
