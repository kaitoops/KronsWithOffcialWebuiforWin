# R语言安装和AKShare集成指南

## 下载方式（多种选择）

### 方式1：官方CRAN镜像（推荐）
- 访问：https://cran.r-project.org/
- 选择 Windows → base → Download R 4.4.1 for Windows

### 方式2：国内镜像（速度快）
- 清华大学镜像：https://mirrors.tuna.tsinghua.edu.cn/CRAN/
- 阿里云镜像：https://mirrors.aliyun.com/CRAN/

### 方式3：使用PowerShell下载
```powershell
# 方法1：使用阿里云镜像
Invoke-WebRequest -Uri "https://mirrors.aliyun.com/CRAN/bin/windows/base/R-4.4.1-win.exe" -OutFile "R-installer.exe"

# 方法2：使用清华大学镜像  
Invoke-WebRequest -Uri "https://mirrors.tuna.tsinghua.edu.cn/CRAN/bin/windows/base/R-4.4.1-win.exe" -OutFile "R-installer.exe"
```

## 安装步骤

1. **运行安装程序**：双击下载的 `R-installer.exe`
2. **选择语言**：建议选择中文
3. **接受协议**：点击"下一步"
4. **选择安装位置**：默认位置即可
5. **选择组件**：全选所有组件
6. **启动选项**：创建桌面快捷方式
7. **完成安装**：点击"完成"

## 验证安装

安装完成后，打开R或RStudio，运行以下命令验证：

```r
# 检查R版本
R.version.string

# 检查基本功能
1 + 1
print("Hello R!")
```

## AKShare R语言集成测试

项目已包含完整的R语言集成脚本 `akshare_r_integration.R`，功能包括：

### 主要功能
- ✅ Python环境自动检测
- ✅ AKShare包导入检查
- ✅ 多种数据源测试（股票、指数、ETF、实时数据）
- ✅ 错误处理和重试机制
- ✅ 详细测试报告生成

### 运行方法
```r
# 方法1：在RStudio中打开并运行
source("akshare_r_integration.R")

# 方法2：命令行运行
Rscript akshare_r_integration.R
```

### 预期输出
脚本将测试以下功能：
1. 股票历史数据获取
2. 指数历史数据获取  
3. ETF数据获取
4. 实时数据获取
5. 生成成功率报告

## 常见问题解决

### Python环境问题
如果提示Python不可用：
```r
# 检查Python路径
reticulate::py_config()

# 设置Python路径（如果需要）
reticulate::use_python("C:/路径/to/python.exe")
```

### AKShare安装问题
```r
# 在R中安装AKShare（通过Python）
reticulate::py_install("akshare")
```

### 网络连接问题
如果数据获取失败，请检查：
- 网络连接是否正常
- 防火墙设置
- 是否需要使用代理

## 下一步

1. 下载并安装R语言
2. 运行 `akshare_r_integration.R` 测试集成效果
3. 根据测试结果优化配置
4. 将R语言集成到WebUI中

## 技术支持

如果遇到问题，请检查：
- R语言是否正确安装
- Python环境是否可用
- AKShare是否安装成功
- 网络连接是否正常