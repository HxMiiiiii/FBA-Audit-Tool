"""
亚马逊 FBA 索赔审计引擎

提供完整的FBA库存损失审计功能，包括：
- CSV文件加载和预处理
- 净丢失计算
- 赔付排除和金额估算
"""

import os
from datetime import datetime, timedelta

try:
    import pandas as pd
except ImportError:
    print("错误：未找到 pandas 库。请运行以下命令安装：")
    print("pip install pandas")
    print("或者如果使用 requirements.txt：pip install -r requirements.txt")
    exit(1)


class FBAAuditEngine:
    """
    亚马逊 FBA 索赔审计引擎类

    提供完整的FBA库存审计功能，从数据加载到报告生成的完整流程。
    """

    def __init__(self):
        """初始化审计引擎"""
        self.default_compensation_rate = 15.0  # 默认赔偿单价

    def load_amazon_report(self, file_path):
        """
        加载亚马逊 CSV 报告文件，支持跳过头部说明文字和自动清理列名

        Args:
            file_path (str): CSV 文件路径

        Returns:
            pd.DataFrame: 处理后的数据框
        """
        try:
            # 检查文件是否存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"找不到文件：{file_path}")

            # 首先尝试用 utf-8-sig 编码读取（处理 BOM）
            try:
                df = pd.read_csv(file_path, encoding='utf-8-sig')
            except UnicodeDecodeError:
                # 如果失败，尝试 unicode_escape 编码
                try:
                    df = pd.read_csv(file_path, encoding='unicode_escape')
                except UnicodeDecodeError:
                    # 最后尝试默认编码
                    df = pd.read_csv(file_path)

            # 检测和跳过头部说明文字
            # 检查第一行是否包含数据表头关键字
            header_keywords = ['date', 'sku', 'fnsku', 'asin', 'product', 'quantity', 'reason']
            first_row = df.columns.tolist()[0].lower() if len(df.columns) > 0 else ''

            # 如果第一行看起来不像表头，尝试找到真正的表头
            skip_rows = 0
            if not any(keyword in first_row for keyword in header_keywords):
                # 逐行检查直到找到包含关键字的行
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    lines = f.readlines()

                for i, line in enumerate(lines):
                    line_lower = line.lower()
                    if any(keyword in line_lower for keyword in header_keywords):
                        skip_rows = i
                        break

                # 重新读取文件，跳过说明文字
                df = pd.read_csv(file_path, encoding='utf-8-sig', skiprows=skip_rows)

            # 清理列名：删除空格和特殊字符
            df.columns = df.columns.str.strip()  # 删除前后空格
            df.columns = df.columns.str.replace(r'[^\w\s-]', '', regex=True)  # 删除特殊字符（保留字母、数字、空格、横线）
            df.columns = df.columns.str.replace(r'\s+', '_', regex=True)  # 将空格替换为下划线

            return df

        except Exception as e:
            print(f"加载文件 {file_path} 时出错：{str(e)}")
            return None

    def calculate_net_loss(self, df_adj):
        """
        计算每个 SKU 的净丢失数量

        Args:
            df_adj (pd.DataFrame): 库存调整报告数据框

        Returns:
            pd.DataFrame: 包含 SKU 和净丢失数量的结果
        """
        if df_adj is None or df_adj.empty:
            print("警告：库存调整报告为空，无法计算净丢失")
            return None

        # 定义原因代码
        target_reasons = ['D', 'E', 'M', 'L']  # 丢失和损坏原因

        # 检查必要的列是否存在
        required_columns = ['sku', 'reason', 'quantity', 'date']
        missing_columns = [col for col in required_columns if col not in df_adj.columns]
        if missing_columns:
            print(f"警告：缺少必要的列：{missing_columns}")
            # 尝试找到可能的列名变体
            column_mapping = {
                'sku': ['sku', 'SKU', 'product_sku'],
                'reason': ['reason', 'adjustment_reason', 'reason_code'],
                'quantity': ['quantity', 'adjusted_quantity', 'qty'],
                'date': ['date', 'adjustment_date', 'event_date']
            }

            for standard_col, variants in column_mapping.items():
                if standard_col not in df_adj.columns:
                    for variant in variants:
                        if variant in df_adj.columns:
                            df_adj = df_adj.rename(columns={variant: standard_col})
                            break

        # 再次检查是否还有缺失的列
        missing_columns = [col for col in required_columns if col not in df_adj.columns]
        if missing_columns:
            print(f"错误：无法找到必要的列：{missing_columns}")
            print(f"可用列：{list(df_adj.columns)}")
            return None

        try:
            # 转换日期列
            df_adj['date'] = pd.to_datetime(df_adj['date'], errors='coerce')
            df_adj = df_adj.dropna(subset=['date'])  # 删除无效日期

            # 时间过滤：仅保留超过30天的记录
            cutoff_date = datetime.now() - timedelta(days=30)
            df_filtered = df_adj[df_adj['date'] < cutoff_date].copy()

            if df_filtered.empty:
                print("信息：30天内无调整记录")
                return pd.DataFrame(columns=['sku', 'net_loss'])

            # 筛选丢失/损坏记录（负数）
            loss_records = df_filtered[
                (df_filtered['reason'].isin(target_reasons)) &
                (df_filtered['quantity'] < 0)
            ].copy()

            # 筛选找回记录（F原因，正数）
            found_records = df_filtered[
                (df_filtered['reason'] == 'F') &
                (df_filtered['quantity'] > 0)
            ].copy()

            # 按SKU聚合计算
            results = []

            # 获取所有相关的SKU
            all_skus = set(loss_records['sku'].unique()) | set(found_records['sku'].unique())

            for sku in all_skus:
                # 计算该SKU的丢失总数（取绝对值，因为是负数）
                sku_losses = loss_records[loss_records['sku'] == sku]['quantity'].abs().sum()

                # 计算该SKU的找回总数
                sku_found = found_records[found_records['sku'] == sku]['quantity'].sum()

                # 计算净丢失：丢失总数 - 找回总数
                net_loss = sku_losses - sku_found

                # 只保留有净丢失的SKU
                if net_loss > 0:
                    results.append({
                        'sku': sku,
                        'net_loss': int(net_loss),
                        'total_lost': int(sku_losses),
                        'total_found': int(sku_found)
                    })

            if not results:
                print("信息：未发现净丢失的SKU")
                return pd.DataFrame(columns=['sku', 'net_loss', 'total_lost', 'total_found'])

            result_df = pd.DataFrame(results)
            result_df = result_df.sort_values('net_loss', ascending=False)

            return result_df

        except Exception as e:
            print(f"计算净丢失时出错：{str(e)}")
            return None

    def calculate_claimable_loss(self, net_loss_df, df_ledger, df_adj=None):
        """
        根据库存分类账报告排除已赔付商品，计算真正可索赔的损失

        Args:
            net_loss_df (pd.DataFrame): 净丢失结果数据框
            df_ledger (pd.DataFrame): 库存分类账报告数据框
            df_adj (pd.DataFrame, optional): 原始库存调整报告，用于判断事件类型

        Returns:
            pd.DataFrame: 真正可索赔的SKU及其数量
        """
        if net_loss_df is None or net_loss_df.empty:
            print("警告：无净丢失数据，无法计算可索赔损失")
            return None

        if df_ledger is None or df_ledger.empty:
            print("警告：库存分类账报告为空，将使用净丢失数据作为可索赔数据")
            return net_loss_df

        # 检查分类账报告的必要列
        required_columns = ['sku', 'reason', 'quantity', 'date']
        missing_columns = [col for col in required_columns if col not in df_ledger.columns]
        if missing_columns:
            print(f"警告：分类账报告缺少必要列：{missing_columns}")
            # 尝试找到可能的列名变体
            column_mapping = {
                'sku': ['sku', 'SKU', 'product_sku'],
                'reason': ['reason', 'adjustment_reason', 'reason_code', 'event_type'],
                'quantity': ['quantity', 'adjusted_quantity', 'qty', 'net_quantity'],
                'date': ['date', 'adjustment_date', 'event_date', 'transaction_date']
            }

            for standard_col, variants in column_mapping.items():
                if standard_col not in df_ledger.columns:
                    for variant in variants:
                        if variant in df_ledger.columns:
                            df_ledger = df_ledger.rename(columns={variant: standard_col})
                            break

        # 再次检查缺失列
        missing_columns = [col for col in required_columns if col not in df_ledger.columns]
        if missing_columns:
            print(f"错误：无法在分类账报告中找到必要列：{missing_columns}")
            print(f"可用列：{list(df_ledger.columns)}")
            return net_loss_df  # 返回原净丢失数据

        try:
            # 转换分类账的日期列
            df_ledger['date'] = pd.to_datetime(df_ledger['date'], errors='coerce')
            df_ledger = df_ledger.dropna(subset=['date'])

            # 时间过滤：仅考虑超过30天的赔付记录（与净丢失保持一致）
            cutoff_date = datetime.now() - timedelta(days=30)
            df_ledger_filtered = df_ledger[df_ledger['date'] < cutoff_date].copy()

            # 筛选赔付入库记录（N代码，正数表示入库）
            compensation_records = df_ledger_filtered[
                (df_ledger_filtered['reason'] == 'N') &
                (df_ledger_filtered['quantity'] > 0)
            ].copy()

            if compensation_records.empty:
                print("信息：未发现赔付入库记录")
                return net_loss_df

            # 计算每个SKU的赔付入库总数
            compensation_by_sku = compensation_records.groupby('sku')['quantity'].sum().to_dict()

            # 计算真正可索赔的损失
            claimable_results = []

            # 如果有原始调整数据，用于判断事件类型
            sku_event_types = {}
            if df_adj is not None:
                target_reasons = ['D', 'E', 'M', 'L']
                for sku in net_loss_df['sku'].unique():
                    sku_records = df_adj[df_adj['sku'] == sku]
                    loss_records = sku_records[
                        (sku_records['reason'].isin(target_reasons)) &
                        (sku_records['quantity'] < 0)
                    ]

                    # 根据最主要的reason判断事件类型
                    if not loss_records.empty:
                        main_reason = loss_records['reason'].value_counts().index[0]
                        if main_reason in ['D', 'E']:  # D=损坏, E=缺失（通常也算损坏）
                            sku_event_types[sku] = '损坏'
                        else:  # M=丢失, L=丢失
                            sku_event_types[sku] = '丢失'
                    else:
                        sku_event_types[sku] = '丢失'  # 默认

            for _, row in net_loss_df.iterrows():
                sku = row['sku']
                net_loss = row['net_loss']

                # 获取该SKU的赔付入库数量
                compensated_qty = compensation_by_sku.get(sku, 0)

                # 计算真正可索赔的数量
                claimable_qty = net_loss - compensated_qty

                # 只保留可索赔数量大于0的SKU
                if claimable_qty > 0:
                    # 判断事件类型
                    event_type = sku_event_types.get(sku, '丢失')

                    # 计算预计金额
                    estimated_amount = claimable_qty * self.default_compensation_rate

                    claimable_results.append({
                        'SKU': sku,
                        '事件类型': event_type,
                        '净丢失数量': int(net_loss),
                        '已赔付数量': int(compensated_qty),
                        '待索赔数量': int(claimable_qty),
                        '预计赔偿单价': self.default_compensation_rate,
                        '预计总额': estimated_amount,
                        # 保留原始字段用于内部计算
                        'total_lost': int(row['total_lost']),
                        'total_found': int(row['total_found'])
                    })

            if not claimable_results:
                print("信息：所有净丢失SKU都已获得赔付")
                return pd.DataFrame(columns=['SKU', '事件类型', '净丢失数量', '已赔付数量', '待索赔数量', '预计赔偿单价', '预计总额'])

            result_df = pd.DataFrame(claimable_results)
            result_df = result_df.sort_values('待索赔数量', ascending=False)

            return result_df

        except Exception as e:
            print(f"计算可索赔损失时出错：{str(e)}")
            return net_loss_df  # 返回原数据作为fallback

    def export_to_excel(self, claimable_results, filename=None):
        """
        将审计结果导出到Excel文件

        Args:
            claimable_results (pd.DataFrame): 可索赔结果数据框
            filename (str, optional): 输出文件名，如果为None则使用默认路径

        Returns:
            tuple: (success, full_path) - 成功状态和完整文件路径
        """
        try:
            # 创建输出文件夹
            output_dir = "FBA_Audit_Reports"
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
                print(f"✓ 创建输出文件夹：{output_dir}")

            # 设置默认文件名
            if filename is None:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"FBA_Audit_Result_{timestamp}.xlsx"

            # 构建完整路径
            full_path = os.path.join(output_dir, filename)

            # 准备导出数据（只保留需要的列）
            export_columns = ['SKU', '事件类型', '净丢失数量', '已赔付数量', '待索赔数量', '预计赔偿单价', '预计总额']
            export_df = claimable_results[export_columns].copy()

            # 导出到Excel
            export_df.to_excel(full_path, index=False)

            print(f"✓ 审计报告已生成：{full_path}")
            print("包含列：SKU、事件类型、净丢失数量、已赔付数量、待索赔数量、预计赔偿单价、预计总额")

            # 显示导出摘要
            total_claimable_value = export_df['预计总额'].sum()
            print(f"\n导出摘要：")
            print(f"- 可索赔SKU数量：{len(export_df)} 个")
            print(f"- 待索赔总数量：{export_df['待索赔数量'].sum()} 个")
            print(f"- 预计赔偿总额：${total_claimable_value:.2f}")

            return True, full_path

        except Exception as e:
            print(f"✗ 生成Excel报告时出错：{str(e)}")
            print("请确保已安装openpyxl库：pip install openpyxl")
            return False, None