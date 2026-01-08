# 亚马逊 FBA 索赔审计工具

一个用于分析亚马逊 FBA 库存损失并生成索赔报告的自动化工具，支持命令行和图形界面两种使用方式。

## ✨ **核心特性**

### 🎯 **智能审计流程**
1. **文件安全校验**：严格验证亚马逊CSV报告格式和必要列
2. **智能数据加载**：自动处理多种编码格式，支持大文件
3. **净丢失计算**：精确计算扣除找回后的真正损失（30天智能过滤）
4. **赔付自动排除**：基于分类账智能匹配已获赔付商品
5. **金额实时估算**：基于默认单价的赔偿金额自动计算
6. **专业报告生成**：自动导出详细的Excel审计报告

### 🔒 **安全与隐私保护**
- **🔐 本地安全计算**：所有数据仅在本地处理，绝不上传至服务器
- **🛡️ 文件格式校验**：严格验证文件完整性，确保使用亚马逊原始报告
- **⚡ 内存智能管理**：大数据文件处理优化，避免内存溢出
- **🚨 异常安全隔离**：完善的错误处理，单个异常不影响整体流程

### 🖥️ **现代化用户界面**
- **图形界面模式**：基于CustomTkinter的现代化GUI，适合普通用户
- **命令行模式**：传统命令行操作，支持脚本集成和自动化
- **实时进度反馈**：审计过程中的每一步都有清晰的状态提示
- **深色/浅色主题**：支持系统主题自动适配

## 架构设计

### 📁 **模块化结构**
```
fba_audit/
├── fba_audit.py                # GUI主程序（CustomTkinter界面）
├── audit_engine.py             # 审计引擎核心模块
├── requirements.txt            # 依赖包列表
├── test_*.csv                  # 测试数据文件
├── FBA_Audit_Reports/          # 输出报告文件夹（运行后自动创建）
│   ├── FBA_Audit_Result_20240115_143022.xlsx
│   └── FBA_Audit_Result_20240116_091530.xlsx
└── README.md                   # 说明文档
```

- **`fba_audit.py`**：图形界面主程序，基于CustomTkinter
- **`audit_engine.py`**：核心业务逻辑，`FBAAuditEngine` 类封装所有数据处理功能

## 功能特性

### 📊 **完整审计流程**
1. **数据加载**：智能加载亚马逊 CSV 报告，支持多种编码格式
2. **净丢失计算**：计算扣除找回后的真正损失
3. **赔付排除**：基于库存分类账排除已获赔付的商品
4. **金额估算**：自动计算预计赔偿金额
5. **报告导出**：生成专业的 Excel 审计报告

### 🎯 **智能分析**
- **原因代码识别**：自动识别丢失(D/E/M/L)和找回(F)记录
- **时间过滤**：只处理超过30天的历史记录
- **SKU匹配**：精确的跨报告SKU匹配
- **金额计算**：基于默认单价的赔偿金额估算

## 安装依赖

### 方法1：一键自动安装（推荐）
```bash
# Windows用户
python install_dependencies.py

# 或运行批处理脚本
install_dependencies.bat
```

### 方法2：使用requirements.txt
```bash
pip install -r requirements.txt
```

### 方法3：手动安装
```bash
pip install "pandas>=1.5.0"
pip install "openpyxl>=3.0.0"
pip install "customtkinter>=5.2.0"
```

### 安装验证
安装完成后，可以运行以下命令验证：
```bash
python -c "import pandas, openpyxl, customtkinter; print('✅ 所有依赖库安装成功！')"
```

## 使用方法

### 📋 **数据准备**

从亚马逊卖家后台下载以下报告：
- **库存调整报告** (`inventory_adjustments.csv`) - 包含商品的增减记录
- **库存分类账报告** (`inventory_ledger.csv`) - 包含赔付记录（可选）

### 🖥️ **图形界面模式（推荐）**

```bash
python fba_audit.py
```

#### 操作步骤：
1. **选择文件**：点击"选择文件"按钮，选择库存调整报告和库存分类账报告
2. **开始审计**：点击"🚀 开始全自动审计"按钮
3. **查看进度**：在底部文本框中实时查看审计进度
4. **获取结果**：审计完成后，点击"📁 打开文件夹"查看生成的Excel报告

#### 界面特性：
- **深色/浅色模式**：自动适配系统主题，支持手动切换
- **实时进度**：审计过程中的每一步都实时显示
- **错误提示**：友好的错误提示和解决建议
- **一键打开**：审计完成后直接打开报告文件夹

### 💻 **命令行模式**

如果需要脚本集成或无GUI环境：

```python
from audit_engine import FBAAuditEngine

# 创建审计引擎实例
engine = FBAAuditEngine()

# 加载数据
df_adj = engine.load_amazon_report('inventory_adjustments.csv')
df_ledger = engine.load_amazon_report('inventory_ledger.csv')

# 计算净丢失
net_loss = engine.calculate_net_loss(df_adj)

# 计算可索赔损失
claimable = engine.calculate_claimable_loss(net_loss, df_ledger, df_adj)

# 导出Excel报告
engine.export_to_excel(claimable, 'my_audit_report.xlsx')
```

### 3. 编程式使用

```python
from audit_engine import FBAAuditEngine

# 创建审计引擎实例
engine = FBAAuditEngine()

# 加载数据
df_adj = engine.load_amazon_report('inventory_adjustments.csv')
df_ledger = engine.load_amazon_report('inventory_ledger.csv')

# 计算净丢失
net_loss = engine.calculate_net_loss(df_adj)

# 计算可索赔损失
claimable = engine.calculate_claimable_loss(net_loss, df_ledger, df_adj)

# 导出Excel报告
engine.export_to_excel(claimable, 'my_audit_report.xlsx')
```

### 3. 查看结果

程序会在 `FBA_Audit_Reports` 文件夹中生成带时间戳的Excel报告文件，例如：
`FBA_Audit_Result_20240115_143022.xlsx`

报告包含以下列：
- **SKU**：商品编码
- **事件类型**：丢失/损坏
- **净丢失数量**：扣除找回后的损失
- **已赔付数量**：已获得的赔付
- **待索赔数量**：仍可索赔的数量
- **预计赔偿单价**：默认15美元
- **预计总额**：预计赔偿金额

## 输出示例

```
=== 亚马逊 FBA 索赔审计工具 ===

✓ 成功加载库存调整报告
✓ 成功加载库存分类账报告

发现 3 个有净丢失的SKU：
----------------------------------------------------------------------------------
SKU                  净丢失数量 总丢失   已找回
----------------------------------------------------------------------------------
B09DEF789            7          7        0
B10GHI012            4          4        0
B12MNO678            4          4        0
----------------------------------------------------------------------------------
净丢失总计：15 个单位

发现 3 个真正可索赔的SKU：
----------------------------------------------------------------------------------------------------
SKU                  可索赔数量 净丢失  已赔付  总丢失  已找回
----------------------------------------------------------------------------------------------------
B12MNO678            2          4       2       4       0
B10GHI012            2          4       2       4       0
B09DEF789            4          7       3       7       0
----------------------------------------------------------------------------------------------------
真正可索赔总计：8 个单位

✓ 审计报告已生成：FBA_Audit_Result.xlsx
包含列：SKU、事件类型、净丢失数量、已赔付数量、待索赔数量、预计赔偿单价、预计总额

导出摘要：
- 可索赔SKU数量：3 个
- 待索赔总数量：8 个
- 预计赔偿总额：$120.00
```

## 原因代码说明

### 库存调整报告
- **D**：损坏 (Damaged)
- **E**：缺失 (Missing)
- **M**：丢失 (Missing)
- **L**：丢失 (Lost)
- **F**：找回 (Found)

### 库存分类账报告
- **N**：赔付入库/调整入库 (Compensation/Reimbursement)

## 自定义配置

### 修改赔偿单价
在代码中找到：
```python
default_compensation_rate = 15.0  # 修改为你实际的赔偿单价
```

### 修改文件路径
```python
adj_file = "your_inventory_adjustments.csv"
ledger_file = "your_inventory_ledger.csv"
```

## 注意事项

1. **时间窗口**：只处理超过30天的记录，避免亚马逊仍在处理的订单
2. **数据完整性**：确保CSV文件包含必要的列（sku, reason, quantity, date）
3. **编码兼容**：自动处理UTF-8 BOM和各种编码格式
4. **列名灵活**：自动识别常见的列名变体

## 故障排除

### 常见问题

**Q: pandas 库未找到**
```bash
pip install pandas
```

**Q: Excel 导出失败**
```bash
pip install openpyxl
```

**Q: 文件编码问题**
程序会自动尝试多种编码格式，如仍有问题请检查CSV文件编码。

**Q: 缺少必要列**
程序会提示缺少的列名，并尝试自动识别常见的列名变体。

## FBAAuditEngine 类 API

### 类初始化
```python
engine = FBAAuditEngine()
```

### 主要方法

#### `load_amazon_report(file_path)`
加载并预处理亚马逊CSV报告文件。

**参数：**
- `file_path` (str): CSV文件路径

**返回值：**
- `pd.DataFrame`: 处理后的数据框

#### `calculate_net_loss(df_adj)`
计算SKU净丢失数量（扣除找回）。

**参数：**
- `df_adj` (pd.DataFrame): 库存调整报告数据框

**返回值：**
- `pd.DataFrame`: 净丢失结果，包含 sku, net_loss, total_lost, total_found 列

#### `calculate_claimable_loss(net_loss_df, df_ledger, df_adj=None)`
计算真正可索赔的损失（排除已赔付）。

**参数：**
- `net_loss_df` (pd.DataFrame): 净丢失结果数据框
- `df_ledger` (pd.DataFrame): 库存分类账报告数据框
- `df_adj` (pd.DataFrame, optional): 原始调整报告，用于判断事件类型

**返回值：**
- `pd.DataFrame`: 可索赔结果，包含完整分析结果

#### `export_to_excel(claimable_results, filename='FBA_Audit_Result.xlsx')`
将审计结果导出到Excel文件。

**参数：**
- `claimable_results` (pd.DataFrame): 可索赔结果数据框
- `filename` (str): 输出文件名

**返回值：**
- `bool`: 导出是否成功

## 版本历史

- **v1.0**：基础净丢失计算
- **v1.1**：添加赔付排除功能
- **v1.2**：添加金额计算和Excel导出
- **v2.0**：模块化重构，引入FBAAuditEngine类
- **v2.1**：🎉 新增图形界面！基于CustomTkinter的现代化GUI，支持深色/浅色主题切换

## 贡献

欢迎提交问题和改进建议！