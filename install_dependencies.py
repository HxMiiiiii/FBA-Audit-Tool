#!/usr/bin/env python
"""
亚马逊 FBA 审计工具依赖安装脚本

自动安装所有必要的Python库依赖
"""

import subprocess
import sys
import os

def run_command(cmd, description):
    """运行命令并显示结果"""
    print(f"\n正在{description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print(f"✅ {description}成功")
            if result.stdout.strip():
                print(f"输出: {result.stdout.strip()}")
        else:
            print(f"❌ {description}失败")
            print(f"错误: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"❌ {description}时发生异常: {str(e)}")
        return False
    return True

def main():
    """主安装流程"""
    print("=" * 50)
    print("亚马逊 FBA 审计工具 - 依赖自动安装")
    print("=" * 50)
    print()

    # 检查Python版本
    print(f"Python版本: {sys.version}")
    print()

    dependencies = [
        ('pandas>=1.5.0', '安装 pandas'),
        ('openpyxl>=3.0.0', '安装 openpyxl'),
        ('customtkinter>=5.2.0', '安装 customtkinter')
    ]

    success_count = 0

    for package, description in dependencies:
        if run_command(f'pip install "{package}"', description):
            success_count += 1
        else:
            print(f"⚠️  {description}失败，将在后续重试")

    print()
    print("=" * 50)
    if success_count == len(dependencies):
        print("🎉 所有依赖库安装完成！")
        print("=" * 50)
        print()
        print("现在您可以运行以下命令：")
        print()
        print("python fba_audit.py          # 启动GUI界面")
        print("python run_gui.py            # 快速启动GUI")
        print()
        print("如需测试安全性功能：")
        print("python test_security.py      # 运行安全测试")
        print()
    else:
        print(f"⚠️  {success_count}/{len(dependencies)} 个依赖安装成功")
        print("请检查网络连接或手动安装失败的依赖")
        print()
        print("手动安装命令：")
        for package, _ in dependencies:
            print(f"pip install \"{package}\"")
        print()

    input("按回车键退出...")

if __name__ == "__main__":
    main()