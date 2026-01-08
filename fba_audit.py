"""
亚马逊 FBA 索赔审计工具 - GUI版本

基于 CustomTkinter 的可视化界面，为普通商户提供简洁直观的操作体验。
"""

import os
import subprocess
import threading
from tkinter import filedialog
import customtkinter as ctk
from audit_engine import FBAAuditEngine


class FBAAuditGUI:
    """FBA审计工具GUI类"""

    def __init__(self):
        """初始化GUI"""
        # 设置外观
        ctk.set_appearance_mode("system")  # 跟随系统主题
        ctk.set_default_color_theme("blue")

        # 创建主窗口
        self.root = ctk.CTk()
        self.root.title("亚马逊 FBA 索赔审计工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # 创建审计引擎
        self.engine = FBAAuditEngine()

        # 文件路径变量
        self.adj_file_path = ctk.StringVar(value="未选择文件")
        self.ledger_file_path = ctk.StringVar(value="未选择文件")

        # 审计状态
        self.is_auditing = False

        # 创建界面组件
        self.create_widgets()

    def create_widgets(self):
        """创建GUI组件"""

        # 主框架
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # 标题
        title_label = ctk.CTkLabel(
            main_frame,
            text="亚马逊 FBA 索赔审计工具",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(20, 10))

        # 隐私保护声明
        privacy_label = ctk.CTkLabel(
            main_frame,
            text="🔒 隐私保护：所有数据仅在本地计算，不会上传至任何服务器",
            font=ctk.CTkFont(size=11),
            text_color="gray60"
        )
        privacy_label.pack(pady=(0, 20))

        # 状态显示区域
        status_frame = ctk.CTkFrame(main_frame, height=30)
        status_frame.pack(fill="x", padx=20, pady=(0, 10))
        status_frame.pack_propagate(False)

        self.status_label = ctk.CTkLabel(
            status_frame,
            text="就绪 - 请选择亚马逊报告文件开始审计",
            font=ctk.CTkFont(size=11),
            text_color="gray70"
        )
        self.status_label.pack(expand=True)

        # 文件选择区域
        files_frame = ctk.CTkFrame(main_frame)
        files_frame.pack(fill="x", padx=20, pady=(0, 20))

        # 库存调整报告文件选择
        adj_frame = ctk.CTkFrame(files_frame)
        adj_frame.pack(fill="x", padx=10, pady=(10, 5))

        adj_label = ctk.CTkLabel(adj_frame, text="库存调整报告：", font=ctk.CTkFont(weight="bold"))
        adj_label.pack(side="left", padx=(10, 5))

        adj_entry = ctk.CTkEntry(adj_frame, textvariable=self.adj_file_path, width=400)
        adj_entry.pack(side="left", padx=(0, 10), fill="x", expand=True)

        adj_button = ctk.CTkButton(adj_frame, text="选择文件", command=self.select_adj_file, width=100)
        adj_button.pack(side="right", padx=(0, 10))

        # 库存分类账报告文件选择
        ledger_frame = ctk.CTkFrame(files_frame)
        ledger_frame.pack(fill="x", padx=10, pady=(5, 10))

        ledger_label = ctk.CTkLabel(ledger_frame, text="库存分类账报告：", font=ctk.CTkFont(weight="bold"))
        ledger_label.pack(side="left", padx=(10, 5))

        ledger_entry = ctk.CTkEntry(ledger_frame, textvariable=self.ledger_file_path, width=400)
        ledger_entry.pack(side="left", padx=(0, 10), fill="x", expand=True)

        ledger_button = ctk.CTkButton(ledger_frame, text="选择文件", command=self.select_ledger_file, width=100)
        ledger_button.pack(side="right", padx=(0, 10))

        # 开始审计按钮
        self.audit_button = ctk.CTkButton(
            main_frame,
            text="🚀 开始全自动审计",
            command=self.start_audit,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.audit_button.pack(pady=(10, 20))

        # 进度显示区域
        progress_frame = ctk.CTkFrame(main_frame)
        progress_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        progress_label = ctk.CTkLabel(progress_frame, text="审计进度：", font=ctk.CTkFont(weight="bold"))
        progress_label.pack(anchor="w", padx=10, pady=(10, 5))

        # 进度文本框（带滚动条）
        self.progress_textbox = ctk.CTkTextbox(progress_frame, wrap="word")
        self.progress_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # 添加滚动条
        scrollbar = ctk.CTkScrollbar(progress_frame, command=self.progress_textbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.progress_textbox.configure(yscrollcommand=scrollbar.set)

        # 底部按钮区域
        bottom_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        bottom_frame.pack(fill="x", padx=20, pady=(0, 20))

        # 主题切换按钮
        self.theme_button = ctk.CTkButton(
            bottom_frame,
            text="切换主题",
            command=self.toggle_theme,
            width=100
        )
        self.theme_button.pack(side="left", padx=(0, 10))

        # 清空进度按钮
        clear_button = ctk.CTkButton(
            bottom_frame,
            text="清空进度",
            command=self.clear_progress,
            width=100
        )
        clear_button.pack(side="left")

        # 版本信息
        version_label = ctk.CTkLabel(
            bottom_frame,
            text="v2.1 - GUI版本",
            font=ctk.CTkFont(size=10)
        )
        version_label.pack(side="right")

    def select_adj_file(self):
        """选择库存调整报告文件"""
        file_path = filedialog.askopenfilename(
            title="选择库存调整报告",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if file_path:
            self.adj_file_path.set(file_path)
            self.log_progress(f"已选择库存调整报告：{os.path.basename(file_path)}")

    def select_ledger_file(self):
        """选择库存分类账报告文件"""
        file_path = filedialog.askopenfilename(
            title="选择库存分类账报告",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if file_path:
            self.ledger_file_path.set(file_path)
            self.log_progress(f"已选择库存分类账报告：{os.path.basename(file_path)}")

    def toggle_theme(self):
        """切换深色/浅色主题"""
        current_mode = ctk.get_appearance_mode()
        if current_mode == "Light":
            ctk.set_appearance_mode("Dark")
            self.theme_button.configure(text="浅色模式")
        else:
            ctk.set_appearance_mode("Light")
            self.theme_button.configure(text="深色模式")

    def clear_progress(self):
        """清空进度显示"""
        self.progress_textbox.delete("0.0", "end")

    def validate_csv_columns(self, file_path, required_columns, file_description):
        """
        验证CSV文件是否包含必要的列

        Args:
            file_path (str): 文件路径
            required_columns (list): 必需的列名列表
            file_description (str): 文件描述（用于错误提示）

        Returns:
            tuple: (is_valid, missing_columns, available_columns)
        """
        try:
            # 尝试读取CSV文件的列名（只读取第一行以提高效率）
            import pandas as pd

            # 首先尝试用 utf-8-sig 编码读取
            try:
                df_sample = pd.read_csv(file_path, encoding='utf-8-sig', nrows=0)
            except UnicodeDecodeError:
                try:
                    df_sample = pd.read_csv(file_path, encoding='unicode_escape', nrows=0)
                except UnicodeDecodeError:
                    df_sample = pd.read_csv(file_path, nrows=0)

            available_columns = df_sample.columns.tolist()

            # 检查列名（支持多种变体）
            column_mapping = {
                'sku': ['sku', 'SKU', 'product_sku', 'asin'],
                'reason': ['reason', 'adjustment_reason', 'reason_code', 'event_type', 'type'],
                'quantity': ['quantity', 'adjusted_quantity', 'qty', 'net_quantity', 'amount'],
                'date': ['date', 'adjustment_date', 'event_date', 'transaction_date', 'datetime']
            }

            missing_columns = []
            found_columns = []

            for required_col in required_columns:
                if required_col in available_columns:
                    found_columns.append(required_col)
                else:
                    # 检查变体
                    variants = column_mapping.get(required_col, [])
                    variant_found = False
                    for variant in variants:
                        if variant in available_columns:
                            found_columns.append(variant)
                            variant_found = True
                            break
                    if not variant_found:
                        missing_columns.append(required_col)

            is_valid = len(missing_columns) == 0

            return is_valid, missing_columns, available_columns

        except Exception as e:
            return False, [f"文件读取失败: {str(e)}"], []

    def log_progress(self, message):
        """记录进度信息"""
        self.progress_textbox.insert("end", f"{message}\n")
        self.progress_textbox.see("end")  # 自动滚动到底部
        self.root.update()

    def update_status(self, message):
        """更新状态栏信息"""
        self.status_label.configure(text=message)
        self.root.update()

    def start_audit(self):
        """开始审计过程"""
        if self.is_auditing:
            return

        # 检查文件是否已选择
        adj_file = self.adj_file_path.get()
        ledger_file = self.ledger_file_path.get()

        if adj_file == "未选择文件":
            self.show_error("请先选择库存调整报告文件")
            return

        if not os.path.exists(adj_file):
            self.show_error("库存调整报告文件不存在")
            return

        # 校验库存调整报告文件格式
        self.update_status("正在校验文件格式...")
        self.log_progress("正在校验文件格式...")
        is_valid, missing_cols, available_cols = self.validate_csv_columns(
            adj_file,
            ['sku', 'reason', 'quantity', 'date'],
            "库存调整报告"
        )

        if not is_valid:
            error_msg = f"库存调整报告文件格式错误！\n\n缺少必要列：{', '.join(missing_cols)}\n\n请确认下载的是亚马逊原始的库存调整报告。\n\n可用列：{', '.join(available_cols)}"
            self.show_error(error_msg)
            return

        # 如果选择了分类账报告，也要校验
        if ledger_file != "未选择文件" and os.path.exists(ledger_file):
            is_valid_ledger, missing_cols_ledger, available_cols_ledger = self.validate_csv_columns(
                ledger_file,
                ['sku', 'reason', 'quantity', 'date'],
                "库存分类账报告"
            )

            if not is_valid_ledger:
                error_msg = f"库存分类账报告文件格式错误！\n\n缺少必要列：{', '.join(missing_cols_ledger)}\n\n请确认下载的是亚马逊原始的库存分类账报告。\n\n可用列：{', '.join(available_cols_ledger)}"
                self.show_error(error_msg)
                return

        self.log_progress("✓ 文件格式校验通过")

        # 开始审计
        self.is_auditing = True
        self.audit_button.configure(state="disabled", text="🔄 审计中...")
        self.clear_progress()
        self.update_status("审计进行中...")
        self.log_progress("开始审计流程...")

        # 在后台线程中运行审计
        audit_thread = threading.Thread(target=self.run_audit, args=(adj_file, ledger_file))
        audit_thread.daemon = True
        audit_thread.start()

    def run_audit(self, adj_file, ledger_file):
        """运行审计逻辑（在后台线程中）"""
        try:
            self.log_progress("=" * 60)
            self.log_progress("🚀 开始亚马逊 FBA 索赔审计")
            self.log_progress("=" * 60)
            self.root.update()  # 强制更新界面

            # 加载库存调整报告
            self.update_status("正在加载库存调整报告...")
            self.log_progress(f"正在加载库存调整报告...")
            self.log_progress(f"文件路径：{os.path.basename(adj_file)}")
            self.root.update()

            df_adj = self.engine.load_amazon_report(adj_file)

            if df_adj is None:
                self.show_error("加载库存调整报告失败，请检查文件格式和内容")
                return

            self.log_progress(f"✓ 成功加载库存调整报告：{df_adj.shape[0]} 行 × {df_adj.shape[1]} 列")
            self.log_progress(f"数据时间范围：{df_adj['date'].min()} 至 {df_adj['date'].max()}")
            self.root.update()

            # 计算SKU净丢失
            self.update_status("正在计算SKU净丢失...")
            self.log_progress("\n" + "-" * 40)
            self.log_progress("正在计算SKU净丢失...")
            self.log_progress("分析30天内外的库存调整记录...")
            self.root.update()

            loss_results = self.engine.calculate_net_loss(df_adj)

            if loss_results is None or loss_results.empty:
                self.log_progress("✓ 未发现需要关注的净丢失SKU")
                self.show_success("审计完成", "未发现需要关注的净丢失SKU")
                return

            self.log_progress(f"✓ 计算完成，发现 {len(loss_results)} 个有净丢失的SKU")
            self.log_progress(f"净丢失总计：{loss_results['net_loss'].sum()} 个单位")

            # 显示最严重的损失
            if len(loss_results) > 0:
                top_loss = loss_results.iloc[0]
                self.log_progress(f"最严重的净丢失：SKU {top_loss['sku']}, 数量 {top_loss['net_loss']} 个")
            self.root.update()

            # 检查是否有分类账报告
            if ledger_file == "未选择文件" or not os.path.exists(ledger_file):
                self.log_progress("⚠️ 未选择或找不到库存分类账报告，跳过赔付排除步骤")
                self.show_success("审计完成", f"发现 {len(loss_results)} 个净丢失SKU，请查看生成的Excel报告")
                return

            # 加载库存分类账报告
            self.log_progress(f"\n正在加载库存分类账报告...")
            self.log_progress(f"文件路径：{os.path.basename(ledger_file)}")
            self.root.update()

            df_ledger = self.engine.load_amazon_report(ledger_file)

            if df_ledger is None:
                self.log_progress("⚠️ 加载库存分类账报告失败，将跳过赔付排除步骤")
                self.log_progress("将基于净丢失数据生成报告...")
                self.root.update()

                # 直接导出净丢失结果
                self.log_progress("\n正在生成审计报告...")
                success, report_path = self.engine.export_to_excel(loss_results)
                if success:
                    self.show_success("审计完成", f"发现 {len(loss_results)} 个净丢失SKU\n（未进行赔付排除）")
                else:
                    self.show_error("Excel导出失败，请检查openpyxl是否已安装")
                return

            self.log_progress(f"✓ 成功加载库存分类账报告：{df_ledger.shape[0]} 行 × {df_ledger.shape[1]} 列")
            self.log_progress(f"赔付记录时间范围：{df_ledger['date'].min()} 至 {df_ledger['date'].max()}")
            self.root.update()

            # 进行赔付排除计算
            self.log_progress("\n" + "-" * 40)
            self.log_progress("正在根据分类账报告排除已赔付商品...")
            self.log_progress("匹配SKU赔付记录并计算可索赔数量...")
            self.root.update()

            claimable_results = self.engine.calculate_claimable_loss(loss_results, df_ledger, df_adj)

            if claimable_results is not None and not claimable_results.empty:
                self.log_progress(f"✓ 赔付排除计算完成，发现 {len(claimable_results)} 个真正可索赔的SKU")
                self.log_progress(f"真正可索赔总计：{claimable_results['待索赔数量'].sum()} 个单位")

                # 显示赔付统计
                total_net_loss = loss_results['net_loss'].sum()
                total_compensated = claimable_results['已赔付数量'].sum()

                if total_net_loss > 0:
                    compensation_rate = (total_compensated / total_net_loss) * 100
                    self.log_progress(f"赔付覆盖率：{compensation_rate:.1f}%")

                # 导出Excel文件
                self.log_progress("\n" + "-" * 40)
                self.log_progress("正在生成专业的Excel审计报告...")
                self.log_progress("包含SKU详情、事件类型、数量统计和金额估算...")
                self.root.update()

                success, report_path = self.engine.export_to_excel(claimable_results)

                if success:
                    self.log_progress("✓ Excel报告生成成功！")
                    self.show_success(
                        "审计完成",
                        f"成功发现 {len(claimable_results)} 个可索赔SKU\n预计赔偿总额：${claimable_results['预计总额'].sum():.2f}"
                    )
                else:
                    self.show_error("Excel导出失败，请检查openpyxl库是否已正确安装")
            else:
                self.log_progress("✓ 所有净丢失SKU都已获得赔付，无需进一步索赔")
                self.show_success("审计完成", "所有净丢失商品都已获得赔付")

        except MemoryError:
            self.log_progress("✗ 内存不足错误：文件过大，请尝试分批处理或增加系统内存")
            self.show_error("内存不足，无法处理此文件\n建议：关闭其他程序或使用更小的文件")
        except PermissionError:
            self.log_progress("✗ 文件权限错误：无法读取或写入文件")
            self.show_error("文件权限错误\n请确保文件未被其他程序占用，且有读写权限")
        except Exception as e:
            error_msg = str(e)
            self.log_progress(f"✗ 审计过程中出错：{error_msg}")

            # 提供更友好的错误提示
            if "No module named" in error_msg:
                friendly_msg = "缺少必要的Python库，请运行：pip install -r requirements.txt"
            elif "UnicodeDecodeError" in error_msg:
                friendly_msg = "文件编码错误，请确认是亚马逊导出的原始CSV文件"
            elif "MemoryError" in error_msg:
                friendly_msg = "文件过大导致内存不足，请尝试分批处理"
            else:
                friendly_msg = f"审计失败：{error_msg}\n\n如问题持续，请检查文件格式或联系技术支持"

            self.show_error(friendly_msg)

        finally:
            # 恢复按钮状态
            self.is_auditing = False
            self.audit_button.configure(state="normal", text="🚀 开始全自动审计")
            self.update_status("审计完成 - 可查看下方进度详情")

    def show_success(self, title, message):
        """显示成功对话框"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x200")
        dialog.resizable(False, False)

        # 居中显示
        dialog.transient(self.root)
        dialog.grab_set()

        # 内容
        success_label = ctk.CTkLabel(dialog, text="✅", font=ctk.CTkFont(size=48))
        success_label.pack(pady=(20, 10))

        message_label = ctk.CTkLabel(dialog, text=message, wraplength=350)
        message_label.pack(pady=(0, 20))

        # 按钮框架
        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(0, 20))

        # 打开文件夹按钮
        def open_folder():
            try:
                output_dir = "FBA_Audit_Reports"
                if os.path.exists(output_dir):
                    if os.name == 'nt':  # Windows
                        os.startfile(output_dir)
                    elif os.name == 'posix':  # macOS/Linux
                        subprocess.run(['open', output_dir] if os.uname().sysname == 'Darwin' else ['xdg-open', output_dir])
                else:
                    self.log_progress("报告文件夹不存在")
            except Exception as e:
                self.log_progress(f"无法打开文件夹：{str(e)}")
            dialog.destroy()

        open_button = ctk.CTkButton(button_frame, text="📁 打开文件夹", command=open_folder)
        open_button.pack(side="left", padx=(0, 10))

        # 关闭按钮
        close_button = ctk.CTkButton(button_frame, text="关闭", command=dialog.destroy)
        close_button.pack(side="right")

    def show_error(self, message):
        """显示错误对话框"""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("错误")
        dialog.geometry("350x150")
        dialog.resizable(False, False)

        # 居中显示
        dialog.transient(self.root)
        dialog.grab_set()

        # 内容
        error_label = ctk.CTkLabel(dialog, text="❌", font=ctk.CTkFont(size=48))
        error_label.pack(pady=(10, 5))

        message_label = ctk.CTkLabel(dialog, text=message, wraplength=300)
        message_label.pack(pady=(0, 15))

        # 关闭按钮
        close_button = ctk.CTkButton(dialog, text="确定", command=dialog.destroy)
        close_button.pack()

    def run(self):
        """运行GUI应用"""
        self.root.mainloop()


def main():
    """主程序入口"""
    app = FBAAuditGUI()
    app.run()


if __name__ == "__main__":
    main()