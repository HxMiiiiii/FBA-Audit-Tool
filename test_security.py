#!/usr/bin/env python
"""
测试安全性功能

验证文件校验和错误处理是否正常工作
"""

import os
import pandas as pd
from fba_audit import FBAAuditGUI

def create_invalid_test_file():
    """创建一个无效的测试文件（缺少必要列）"""
    invalid_data = {
        'product_name': ['商品A', '商品B', '商品C'],
        'sales': [100, 200, 300],
        'category': ['电子', '服装', '家居']
    }
    df = pd.DataFrame(invalid_data)
    df.to_csv('test_invalid.csv', index=False)
    print("创建无效测试文件：test_invalid.csv")

def test_column_validation():
    """测试列名校验功能"""
    print("\n" + "="*50)
    print("测试文件校验功能")
    print("="*50)

    # 创建GUI实例但不运行界面
    gui = FBAAuditGUI()

    # 测试有效文件
    print("测试有效文件校验...")
    is_valid, missing, available = gui.validate_csv_columns(
        'test_inventory_adjustments.csv',
        ['sku', 'reason', 'quantity', 'date'],
        "测试文件"
    )
    print(f"有效文件校验结果: {is_valid}")
    print(f"缺失列: {missing}")
    print(f"可用列: {available[:5]}...")  # 只显示前5个

    # 创建并测试无效文件
    create_invalid_test_file()
    print("\n测试无效文件校验...")
    is_valid, missing, available = gui.validate_csv_columns(
        'test_invalid.csv',
        ['sku', 'reason', 'quantity', 'date'],
        "无效测试文件"
    )
    print(f"无效文件校验结果: {is_valid}")
    print(f"缺失列: {missing}")
    print(f"可用列: {available}")

    # 清理测试文件
    if os.path.exists('test_invalid.csv'):
        os.remove('test_invalid.csv')
        print("清理测试文件完成")

if __name__ == "__main__":
    test_column_validation()
    print("\n安全性测试完成！")