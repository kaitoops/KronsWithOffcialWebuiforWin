# 整合版Kronos Web UI

## 项目概述

整合版Kronos Web UI融合了原始WebUI的模型预测功能和AKShare集成版的R数据分析功能，提供完整的数据分析和预测解决方案。

## 功能特性

### ✅ 核心功能
- **模型预测功能**: Kronos模型加载、数据预测、结果可视化
- **AKShare数据获取**: 实时股票数据、ETF数据、市场数据
- **R数据分析**: 高级统计分析、时间序列分析、可视化
- **数据文件管理**: 本地数据文件上传、下载、管理

### 🔧 技术特性
- Flask Web框架
- Plotly数据可视化
- 多模型支持 (Kronos-mini/small/base)
- 实时数据更新
- 响应式Web界面

## 快速开始

### 1. 环境准备

确保已安装Python 3.8+，然后安装依赖：

```bash
pip install -r requirements.txt
```

### 2. 启动应用

#### 方式一：使用启动脚本（推荐）
```bash
python run_integrated_webui.py
```

#### 方式二：直接运行
```bash
python integrated_webui.py
```

### 3. 访问应用

打开浏览器访问：http://localhost:5000

## 功能模块说明

### 模型预测模块
- **模型加载**: 支持加载Kronos-mini/small/base模型
- **数据预测**: 基于历史数据进行时间序列预测
- **结果可视化**: 交互式图表展示预测结果

### AKShare数据模块
- **股票数据**: 实时获取A股、港股、美股数据
- **ETF数据**: 基金数据获取和分析
- **市场数据**: 宏观经济数据、行业数据

### R分析模块
- **统计分析**: 描述性统计、相关性分析
- **时间序列分析**: ARIMA模型、季节性分析
- **可视化**: R语言强大的绘图功能

## 文件结构

```
kronosWithOfficalWebui/
├── integrated_webui.py          # 整合版WebUI主应用
├── run_integrated_webui.py       # 启动脚本
├── requirements.txt              # 依赖包列表
├── webui/                        # WebUI相关文件
│   ├── templates/
│   │   └── index_integrated.html # 整合版前端模板
│   └── static/                   # 静态资源
├── data/                         # 数据文件目录
├── prediction_results/           # 预测结果目录
└── README_integrated.md          # 本说明文件
```

## API接口

### 模型相关
- `GET /api/available-models` - 获取可用模型列表
- `POST /api/load-model` - 加载指定模型
- `GET /api/model-status` - 获取模型状态

### 数据相关
- `GET /api/data-files` - 获取数据文件列表
- `POST /api/load-data` - 加载数据文件
- `POST /api/save-prediction` - 保存预测结果

### AKShare相关
- `GET /api/akshare/stocks` - 获取股票数据
- `GET /api/akshare/etfs` - 获取ETF数据
- `POST /api/akshare/analyze` - 分析AKShare数据

### R分析相关
- `POST /api/r/analysis` - 执行R分析
- `GET /api/r/status` - 获取R分析状态

## 配置说明

### 模型配置
在 `integrated_webui.py` 中配置可用模型：

```python
AVAILABLE_MODELS = {
    'kronos-mini': 'NeoQuasar/Kronos-mini',
    'kronos-small': 'NeoQuasar/Kronos-small', 
    'kronos-base': 'NeoQuasar/Kronos-base'
}
```

### 路径配置
- **Python路径**: `C:\\Program Files\\Python310\\python.exe`
- **R路径**: `C:\\Program Files\\R\\R-4.5.1\\bin\\Rscript.exe`
- **数据目录**: `./data/`
- **预测结果目录**: `./prediction_results/`

## 故障排除

### 常见问题

1. **端口占用错误**
   ```
   Address already in use
   ```
   解决方案：更改端口号或停止占用端口的进程

2. **依赖安装失败**
   ```
   ModuleNotFoundError
   ```
   解决方案：检查Python版本，重新安装依赖

3. **模型加载失败**
   ```
   Model not found
   ```
   解决方案：检查模型路径和网络连接

### 日志查看
应用启动时会显示详细的日志信息，包括：
- 依赖检查结果
- 模型加载状态
- 服务启动信息

## 开发说明

### 添加新功能
1. 在 `integrated_webui.py` 中添加新的路由函数
2. 在 `index_integrated.html` 中添加对应的前端界面
3. 更新API文档

### 自定义配置
修改 `integrated_webui.py` 中的配置变量：
- `AVAILABLE_MODELS`: 可用模型列表
- `LOCAL_MODEL_DIR`: 本地模型目录
- `DATA_DIR`: 数据文件目录

## 许可证

本项目基于MIT许可证开源。

## 技术支持

如有问题或建议，请提交Issue或联系开发团队。