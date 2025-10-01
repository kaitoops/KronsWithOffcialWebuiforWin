# Kronos Financial Prediction Web UI - AKShare R集成版

## 📋 项目概述

本项目将AKShare数据采集功能和R数据分析功能整合到Kronos金融预测WebUI中，提供完整的金融数据获取、分析和预测解决方案。

## 🚀 功能特性

### 数据采集功能
- ✅ **AKShare股票数据**: 获取A股历史数据（日线、周线、月线）
- ✅ **AKShare ETF数据**: 获取ETF基金历史数据
- ✅ **本地数据加载**: 支持加载本地CSV数据文件
- ✅ **实时数据获取**: 支持实时股票数据获取

### 数据分析功能
- ✅ **R基本统计分析**: 描述性统计、相关性分析
- ✅ **R技术指标分析**: 移动平均线、RSI等技术指标
- ✅ **数据可视化**: 交互式图表展示
- ✅ **数据预览**: 表格形式展示数据详情

### 预测功能
- ✅ **Kronos模型集成**: 支持多种Kronos预测模型
- ✅ **自定义预测参数**: 可调整历史数据长度和预测长度
- ✅ **预测结果可视化**: 图表展示预测结果

## 🛠️ 环境要求

### 必需组件
1. **Python 3.10.11** - 主程序运行环境
2. **R 4.5.1** - R数据分析环境
3. **AKShare 1.17.57** - 金融数据采集库
4. **reticulate R包** - Python-R集成包

### 推荐配置
- 操作系统: Windows 10/11
- 内存: 8GB RAM 或更高
- 存储: 1GB 可用空间

## 📥 安装指南

### 1. 安装Python 3.10.11
```bash
# 从Python官网下载安装包
https://www.python.org/downloads/release/python-31011/
```

### 2. 安装R 4.5.1
```bash
# 从CRAN下载安装包
https://cran.r-project.org/bin/windows/base/
```

### 3. 安装AKShare
```bash
pip install akshare==1.17.57
```

### 4. 安装reticulate R包
```R
# 在R中执行
install.packages("reticulate")
```

### 5. 验证安装
运行环境检查脚本：
```bash
python run_akshare_webui.py
```

## 🎯 快速开始

### 1. 启动WebUI
```bash
python run_akshare_webui.py
```

### 2. 访问Web界面
打开浏览器访问：`http://localhost:5000`

### 3. 使用流程

#### 第一步：获取数据
1. 选择"AKShare数据"标签
2. 选择数据类型（股票/ETF）
3. 输入股票代码（如：000001）
4. 设置时间范围
5. 点击"获取AKShare数据"

#### 第二步：数据分析
1. 切换到"R分析"标签
2. 选择分析类型（基本/技术）
3. 点击"执行R分析"
4. 查看分析结果

#### 第三步：运行预测
1. 设置预测参数
2. 点击"运行预测"
3. 查看预测结果

## 📊 数据接口说明

### AKShare数据接口

#### 股票历史数据
- **接口**: `stock_zh_a_hist`
- **参数**: 
  - `symbol`: 股票代码（如：000001）
  - `period`: 数据周期（daily/weekly/monthly）
  - `start_date`: 开始日期（YYYYMMDD）
  - `end_date`: 结束日期（YYYYMMDD）

#### ETF数据
- **接口**: `fund_etf_hist_sina`
- **参数**:
  - `symbol`: ETF代码（如：sh510300）

### R分析功能

#### 基本统计分析
- 描述性统计（均值、标准差等）
- 相关性分析
- 数据分布分析

#### 技术指标分析
- 移动平均线（MA5、MA20）
- 相对强弱指数（RSI）
- 其他技术指标

## 🔧 API接口文档

### 数据文件列表
```http
GET /api/data-files
```

### 加载数据文件
```http
POST /api/load-data
Content-Type: application/json

{
    "file_path": "/path/to/data.csv"
}
```

### 获取股票数据
```http
POST /api/akshare/stock-data
Content-Type: application/json

{
    "symbol": "000001",
    "start_date": "20240901",
    "end_date": "20240927",
    "period": "daily"
}
```

### 获取ETF数据
```http
POST /api/akshare/etf-data
Content-Type: application/json

{
    "symbol": "sh510300"
}
```

### 执行R分析
```http
POST /api/r/analysis
Content-Type: application/json

{
    "file_path": "/path/to/data.csv",
    "analysis_type": "basic"
}
```

### 环境状态检查
```http
GET /api/environment/status
```

## 📁 项目结构

```
kronosWithOfficalWebui/
├── webui/                          # WebUI应用目录
│   ├── app_with_akshare_r.py      # 主应用文件（AKShare R集成版）
│   ├── templates/                  # HTML模板目录
│   │   └── index_with_akshare_r.html  # 主界面模板
│   └── static/                    # 静态资源目录
├── data/                          # 数据文件目录
├── run_akshare_webui.py          # 启动脚本
├── akshare_final_simple.R        # R配置脚本
└── AKSHARE_R_WEBUI_README.md     # 本文档
```

## 🐛 常见问题

### Q: AKShare导入失败
**A**: 检查Python路径和AKShare安装：
```bash
python -c "import akshare; print(akshare.__version__)"
```

### Q: R环境连接失败
**A**: 检查R安装和reticulate包：
```R
library(reticulate)
use_python("C:/Program Files/Python310/python.exe")
```

### Q: 数据获取失败
**A**: 检查网络连接和股票代码格式

### Q: 预测功能不可用
**A**: 确保Kronos模型文件已正确配置

## 🔄 更新日志

### v1.0.0 (2024-09-27)
- ✅ 初始版本发布
- ✅ AKShare数据采集集成
- ✅ R数据分析功能集成
- ✅ WebUI界面优化
- ✅ 完整的API接口

## 📞 技术支持

如有问题或建议，请通过以下方式联系：
- 项目GitHub仓库
- 开发者邮箱
- 技术讨论群

## 📄 许可证

本项目基于MIT许可证开源。

---

**注意**: 本工具仅供学习和研究使用，不构成投资建议。金融市场有风险，投资需谨慎。