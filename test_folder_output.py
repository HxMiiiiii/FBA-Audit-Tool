#!/usr/bin/env python
"""
测试输出文件夹功能

验证Excel报告是否正确保存到FBA_Audit_Reports文件夹中
"""

import os
import pandas as pd
from audit_engine import FBAAuditEngine

def test_folder_output():
    """测试输出文件夹功能"""
    print("测试Excel报告输出到文件夹功能")
    print("=" * 50)

    # 创建测试数据
    test_data = {
        'SKU': ['TEST001', 'TEST002'],
        '事件类型': ['丢失', '损坏'],
        '净丢失数量': [5, 3],
        '已赔付数量': [2, 1],
        '待索赔数量': [3, 2],
        '预计赔偿单价': [15.0, 15.0],
        '预计总额': [45.0, 30.0]
    }
    test_df = pd.DataFrame(test_data)

    # 创建审计引擎
    engine = FBAAuditEngine()

    # 测试导出
    print("正在导出测试报告...")
    success, file_path = engine.export_to_excel(test_df, "test_output.xlsx")

    if success:
        print(f"✅ 导出成功！文件路径：{file_path}")

        # 检查文件是否存在
        if os.path.exists(file_path):
            print("✅ 文件存在确认")
            file_size = os.path.getsize(file_path)
            print(f"文件大小：{file_size} 字节")

            # 读取并验证内容
            try:
                df_read = pd.read_excel(file_path)
                print(f"✅ 文件可正常读取，包含 {len(df_read)} 行数据")
                print(f"列名：{list(df_read.columns)}")

                # 清理测试文件
                os.remove(file_path)
                print("✅ 清理测试文件完成")

            except Exception as e:
                print(f"❌ 读取文件失败：{e}")
        else:
            print("❌ 文件不存在")

        # 检查文件夹
        output_dir = "FBA_Audit_Reports"
        if os.path.exists(output_dir):
            print(f"✅ 输出文件夹存在：{output_dir}")
            files_in_dir = os.listdir(output_dir)
            print(f"文件夹中的文件：{files_in_dir}")

            # 如果文件夹为空，删除它
            if not files_in_dir:
                os.rmdir(output_dir)
                print("✅ 清理空文件夹完成")
        else:
            print("❌ 输出文件夹不存在")

    else:
        print("❌ 导出失败")

    print("\n测试完成！")

if __name__ == "__main__":
    test_folder_output()