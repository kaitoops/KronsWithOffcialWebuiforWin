# Kronos With Official WebUI - 金融预测AI系统

[English](#english) | [中文](#中文)

---

<a name="english"></a>
## 🌟 Kronos With Official WebUI - Financial Prediction AI System

A comprehensive financial prediction system integrating Kronos AI models with official WebUI, featuring AKShare data integration, R language analysis, and robust error tracking.

### 🚀 Features

- **AI-Powered Financial Prediction**: Integration with Kronos AI models (mini, small, base)
- **Multi-Data Source Support**: AKShare, ETF data, stock market data
- **R Language Integration**: Advanced statistical analysis capabilities
- **Real-time Error Tracking**: Comprehensive logging and monitoring system
- **Multi-language Interface**: Full Chinese and English support
- **Web-based Dashboard**: Modern, responsive web interface

### 📊 System Architecture

```
Kronos WebUI System
├── Frontend (Web Interface)
│   ├── Data Visualization
│   ├── Model Prediction Interface
│   └── Real-time Monitoring
├── Backend (Python Flask)
│   ├── Kronos Model Integration
│   ├── AKShare Data Integration
│   ├── R Language Bridge
│   └── Error Tracking System
└── Data Processing
    ├── Real-time Data Fetching
    ├── Data Validation
    └── Prediction Results
```

### 🛠️ Installation & Setup

#### Prerequisites
- Python 3.8+
- R Language (for advanced analysis)
- Git

#### Quick Start
```bash
# Clone the repository
git clone https://github.com/your-username/KronsWithOffcialWebuiforWin.git
cd KronsWithOffcialWebuiforWin

# Install dependencies
pip install -r setup/requirements.txt

# Start the WebUI server
python integrated_webui.py
```

#### Advanced Setup
For full functionality including R integration:
```bash
# Run R setup scripts
Rscript scripts/complete_akshare_setup.R

# Configure environment
./scripts/setup_r_environment.ps1
```

### 📁 Project Structure

```
KronsWithOffcialWebuiforWin/
├── docs/                 # Documentation
├── scripts/              # Scripts (R, PowerShell, Python)
├── config/               # Configuration files
├── tests/                # Test scripts
├── utils/                # Utility tools
├── setup/               # Setup and installation files
├── data/                # Data files
├── logs/                # Log files
├── models/              # AI models
└── webui/               # Web interface components
```

### 🔧 Usage

#### Starting the WebUI
```bash
python integrated_webui.py
```
Access the interface at: `http://localhost:5000`

#### Data Fetching
```python
# Example: Fetch ETF data
from scripts.download_etf_data import download_etf_data
data = download_etf_data("588000", "2020-01-01", "2023-12-31")
```

#### Model Prediction
```python
# Example: Make predictions
from model.kronos import KronosModel
model = KronosModel("Kronos-mini")
predictions = model.predict(stock_data)
```

### 📈 Features Overview

#### Core Features
- **Real-time Data Integration**: Live market data from multiple sources
- **AI Prediction Engine**: Kronos model integration for accurate predictions
- **Multi-timeframe Analysis**: Support for various time periods
- **Error Resilience**: Robust error handling and recovery

#### Advanced Features
- **R Language Bridge**: Statistical analysis and visualization
- **Custom Model Training**: Fine-tuning capabilities
- **Batch Processing**: Handle multiple predictions efficiently
- **Export Functionality**: Results export in multiple formats

### 🐛 Troubleshooting

Common issues and solutions:

#### Port Conflicts
If port 5000 is occupied:
```bash
python integrated_webui.py --port 5001
```

#### Model Loading Issues
Check model availability:
```bash
python utils/check_models.py
```

#### R Integration Problems
Verify R installation:
```bash
Rscript scripts/test_r_installation.R
```

### 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](docs/CONTRIBUTING.md) for details.

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/your-username/KronsWithOffcialWebuiforWin/issues)
- **Email**: your-email@example.com

---

<a name="中文"></a>
## 🌟 Kronos With Official WebUI - 金融预测AI系统

一个集成了Kronos AI模型与官方WebUI的综合性金融预测系统，具有AKShare数据集成、R语言分析和强大的错误追踪功能。

### 🚀 功能特性

- **AI驱动的金融预测**: 集成Kronos AI模型（mini、small、base版本）
- **多数据源支持**: AKShare、ETF数据、股票市场数据
- **R语言集成**: 高级统计分析能力
- **实时错误追踪**: 全面的日志记录和监控系统
- **多语言界面**: 完整的中英文支持
- **基于Web的仪表板**: 现代化、响应式的Web界面

### 📊 系统架构

```
Kronos WebUI 系统
├── 前端（Web界面）
│   ├── 数据可视化
│   ├── 模型预测界面
│   └── 实时监控
├── 后端（Python Flask）
│   ├── Kronos模型集成
│   ├── AKShare数据集成
│   ├── R语言桥接
│   └── 错误追踪系统
└── 数据处理
    ├── 实时数据获取
    ├── 数据验证
    └── 预测结果处理
```

### 🛠️ 安装与设置

#### 系统要求
- Python 3.8+
- R语言（用于高级分析）
- Git

#### 快速开始
```bash
# 克隆仓库
git clone https://github.com/your-username/KronsWithOffcialWebuiforWin.git
cd KronsWithOffcialWebuiforWin

# 安装依赖
pip install -r setup/requirements.txt

# 启动WebUI服务器
python integrated_webui.py
```

#### 高级设置
如需完整功能（包括R集成）：
```bash
# 运行R设置脚本
Rscript scripts/complete_akshare_setup.R

# 配置环境
./scripts/setup_r_environment.ps1
```

### 📁 项目结构

```
KronsWithOffcialWebuiforWin/
├── docs/                 # 文档
├── scripts/              # 脚本（R、PowerShell、Python）
├── config/               # 配置文件
├── tests/                # 测试脚本
├── utils/                # 工具文件
├── setup/               # 安装和设置文件
├── data/                # 数据文件
├── logs/                # 日志文件
├── models/              # AI模型
└── webui/               # Web界面组件
```

### 🔧 使用方法

#### 启动WebUI
```bash
python integrated_webui.py
```
访问界面：`http://localhost:5000`

#### 数据获取
```python
# 示例：获取ETF数据
from scripts.download_etf_data import download_etf_data
data = download_etf_data("588000", "2020-01-01", "2023-12-31")
```

#### 模型预测
```python
# 示例：进行预测
from model.kronos import KronosModel
model = KronosModel("Kronos-mini")
predictions = model.predict(stock_data)
```

### 📈 功能概述

#### 核心功能
- **实时数据集成**: 来自多个数据源的实时市场数据
- **AI预测引擎**: Kronos模型集成，提供准确预测
- **多时间框架分析**: 支持多种时间周期
- **错误恢复能力**: 强大的错误处理和恢复机制

#### 高级功能
- **R语言桥接**: 统计分析和可视化
- **自定义模型训练**: 微调能力
- **批量处理**: 高效处理多个预测任务
- **导出功能**: 多种格式的结果导出

### 🐛 故障排除

常见问题及解决方案：

#### 端口冲突
如果端口5000被占用：
```bash
python integrated_webui.py --port 5001
```

#### 模型加载问题
检查模型可用性：
```bash
python utils/check_models.py
```

#### R集成问题
验证R安装：
```bash
Rscript scripts/test_r_installation.R
```

### 🤝 贡献指南

我们欢迎贡献！请查看[贡献指南](docs/CONTRIBUTING.md)了解详情。

### 📄 许可证

本项目采用MIT许可证 - 详见[LICENSE](LICENSE)文件。

### 📞 支持

- **文档**: [docs/](docs/)
- **问题反馈**: [GitHub Issues](https://github.com/your-username/KronsWithOffcialWebuiforWin/issues)
- **邮箱**: your-email@example.com