#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
条码生成器 - 支持多种条码格式
支持 Windows / macOS / Linux
"""

import os
import barcode
from barcode.writer import ImageWriter
from barcode.errors import BarcodeError

# 支持的条码格式
SUPPORTED_FORMATS = {
    'code128': barcode.Code128,
    'code39': barcode.Code39,
    'ean13': barcode.EAN13,
    'ean8': barcode.EAN8,
    'ean14': barcode.EAN14,
    'upca': barcode.UPCA,
    'isbn13': barcode.ISBN13,
    'isbn10': barcode.ISBN10,
    'issn': barcode.ISSN,
    'pzn': barcode.PZN,
    'jan': barcode.JAN,
}


def generate_barcode(data: str, format_type: str = 'code128', output_path: str = None, 
                     filename: str = 'barcode', show_text: bool = True) -> str:
    """
    生成条码图片
    
    Args:
        data: 条码数据内容
        format_type: 条码格式，默认为 code128
        output_path: 输出目录，默认为当前目录
        filename: 输出文件名（不含扩展名）
        show_text: 是否在条码下方显示文本
    
    Returns:
        生成的文件路径
    """
    format_type = format_type.lower()
    
    if format_type not in SUPPORTED_FORMATS:
        raise ValueError(f"不支持的条码格式: {format_type}。支持的格式: {', '.join(SUPPORTED_FORMATS.keys())}")
    
    # 获取条码类
    barcode_class = SUPPORTED_FORMATS[format_type]
    
    # 设置输出路径
    if output_path is None:
        output_path = os.getcwd()
    
    # 确保输出目录存在
    os.makedirs(output_path, exist_ok=True)
    
    # 创建条码生成器（使用 ImageWriter 生成图片）
    writer = ImageWriter()
    writer.set_options({'write_text': show_text})
    
    try:
        # 生成条码
        barcode_instance = barcode_class(data, writer=writer)
        
        # 保存文件
        full_path = os.path.join(output_path, filename)
        saved_path = barcode_instance.save(full_path)
        
        return saved_path
    except BarcodeError as e:
        raise ValueError(f"生成条码失败: {e}")


def list_supported_formats():
    """列出所有支持的条码格式"""
    print("\n支持的条码格式：")
    print("-" * 40)
    for i, fmt in enumerate(SUPPORTED_FORMATS.keys(), 1):
        print(f"  {i}. {fmt}")
    print("-" * 40)


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='条码生成器')
    parser.add_argument('data', nargs='?', help='条码数据内容')
    parser.add_argument('-f', '--format', default='code128', help='条码格式 (默认: code128)')
    parser.add_argument('-o', '--output', default='.', help='输出目录 (默认: 当前目录)')
    parser.add_argument('-n', '--name', default='barcode', help='输出文件名 (默认: barcode)')
    parser.add_argument('--no-text', action='store_true', help='不显示条码下方的文本')
    parser.add_argument('-l', '--list', action='store_true', help='列出支持的条码格式')
    
    args = parser.parse_args()
    
    if args.list:
        list_supported_formats()
        return
    
    if not args.data:
        parser.print_help()
        list_supported_formats()
        return
    
    try:
        saved_path = generate_barcode(
            data=args.data,
            format_type=args.format,
            output_path=args.output,
            filename=args.name,
            show_text=not args.no_text
        )
        print(f"条码生成成功: {saved_path}")
    except ValueError as e:
        print(f"错误: {e}")


if __name__ == '__main__':
    main()
