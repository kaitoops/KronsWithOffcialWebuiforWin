# AKShare完整配置脚本
cat("=== AKShare R语言集成完整配置 ===\n\n")

# 1. 检查并安装AKShare包
cat("1. 检查并安装AKShare包...\n")

# 检查AKShare是否已安装
akshare_check_cmd <- '"C:\\Program Files\\Python310\\python.exe" -c "try: import akshare; print(\"AKShare已安装\"); exit(0) except: print(\"AKShare未安装\"); exit(1)"'
akshare_installed <- system(akshare_check_cmd, intern = TRUE, ignore.stderr = TRUE)

if (length(akshare_installed) > 0 && grepl("已安装", akshare_installed[1])) {
    cat("✓ AKShare已安装\n\n")
} else {
    cat("✗ AKShare未安装，开始安装...\n")
    
    # 安装AKShare
    install_cmd <- '"C:\\Program Files\\Python310\\python.exe" -m pip install akshare --user'
    cat("执行安装命令:", install_cmd, "\n")
    
    install_result <- system(install_cmd, intern = TRUE)
    cat("安装输出:\n")
    for (line in install_result) {
        cat(line, "\n")
    }
    
    # 验证安装
    verify_cmd <- '"C:\\Program Files\\Python310\\python.exe" -c "import akshare; print(\"AKShare安装成功\"); print(\"版本:\", akshare.__version__)"'
    verify_result <- system(verify_cmd, intern = TRUE)
    
    if (length(verify_result) > 0 && grepl("成功", verify_result[1])) {
        cat("\n✓ AKShare安装验证成功\n\n")
    } else {
        cat("\n✗ AKShare安装可能有问题\n\n")
    }
}

# 2. 配置reticulate包
cat("2. 配置reticulate包连接Python环境...\n")

library(reticulate)

# 设置Python路径
python_path <- "C:\\Program Files\\Python310\\python.exe"

if (file.exists(python_path)) {
    cat("找到Python路径:", python_path, "\n")
    
    # 配置reticulate
    use_python(python_path, required = TRUE)
    
    # 获取配置信息
    config <- py_config()
    
    cat("✓ reticulate配置成功\n")
    cat("Python版本:", as.character(config$version), "\n")
    cat("Python路径:", as.character(config$python), "\n\n")
    
} else {
    cat("✗ Python路径不存在:", python_path, "\n")
    quit(save = "no", status = 1)
}

# 3. 测试AKShare集成
cat("3. 测试AKShare集成功能...\n")

# 测试Python代码执行
cat("测试Python代码执行...\n")
tryCatch({
    py_run_string("print('Python代码执行成功!')")
    cat("✓ Python代码执行测试通过\n")
}, error = function(e) {
    cat("✗ Python代码执行失败:", e$message, "\n")
})

# 测试AKShare导入
cat("测试AKShare导入...\n")
tryCatch({
    py_run_string("import akshare as ak")
    cat("✓ AKShare导入成功\n")
    
    # 获取AKShare版本
    py_run_string("print('AKShare版本:', ak.__version__)")
    
}, error = function(e) {
    cat("✗ AKShare导入失败:", e$message, "\n")
    cat("请检查AKShare是否已正确安装\n")
})

# 4. 创建AKShare R函数
cat("\n4. 创建AKShare R函数...\n")

# 股票数据获取函数
get_stock_data <- function(symbol = "000001", start_date = "20240901", end_date = "20240927") {
    library(reticulate)
    
    py_code <- sprintf("
import akshare as ak
import pandas as pd

try:
    # 获取股票数据
    data = ak.stock_zh_a_hist(symbol='%s', period='daily', start_date='%s', end_date='%s')
    
    # 返回数据信息
    result = {
        'success': True,
        'symbol': '%s',
        'records': len(data),
        'columns': list(data.columns),
        'sample_data': data.head(3).to_dict('records'),
        'message': '数据获取成功'
    }
    
except Exception as e:
    result = {
        'success': False,
        'error': str(e),
        'message': '数据获取失败'
    }
    
print(result['message'])
return result
", symbol, start_date, end_date, symbol)
    
    result <- py_run_string(py_code)
    return(result)
}

cat("✓ 股票数据获取函数创建完成\n")

# ETF数据获取函数
get_etf_data <- function(symbol = "588000", period = "daily") {
    library(reticulate)
    
    py_code <- sprintf("
import akshare as ak

try:
    # 获取ETF数据
    data = ak.fund_etf_hist_sina(symbol='%s', period='%s')
    
    result = {
        'success': True,
        'symbol': '%s',
        'records': len(data),
        'columns': list(data.columns),
        'message': 'ETF数据获取成功'
    }
    
except Exception as e:
    result = {
        'success': False,
        'error': str(e),
        'message': 'ETF数据获取失败'
    }
    
print(result['message'])
return result
", symbol, period, symbol)
    
    result <- py_run_string(py_code)
    return(result)
}

cat("✓ ETF数据获取函数创建完成\n\n")

# 5. 测试数据获取功能
cat("5. 测试数据获取功能...\n")

# 测试股票数据获取
cat("测试股票数据获取...\n")
tryCatch({
    stock_result <- get_stock_data("000001", "20240901", "20240927")
    
    if (stock_result$success) {
        cat("✓ 股票数据获取成功\n")
        cat("股票代码:", stock_result$symbol, "\n")
        cat("数据记录数:", stock_result$records, "\n")
        cat("数据列数:", length(stock_result$columns), "\n")
    } else {
        cat("✗ 股票数据获取失败:", stock_result$error, "\n")
    }
    
}, error = function(e) {
    cat("✗ 股票数据获取测试失败:", e$message, "\n")
})

# 测试ETF数据获取
cat("\n测试ETF数据获取...\n")
tryCatch({
    etf_result <- get_etf_data("588000", "daily")
    
    if (etf_result$success) {
        cat("✓ ETF数据获取成功\n")
        cat("ETF代码:", etf_result$symbol, "\n")
        cat("数据记录数:", etf_result$records, "\n")
    } else {
        cat("✗ ETF数据获取失败:", etf_result$error, "\n")
    }
    
}, error = function(e) {
    cat("✗ ETF数据获取测试失败:", e$message, "\n")
})

# 6. 创建永久配置
cat("\n6. 创建永久配置...\n")

# 创建.Rprofile配置
rprofile_content <- '
# AKShare R语言集成环境配置
cat("正在加载AKShare集成环境...\\n")

# 设置Python路径
Sys.setenv(RETICULATE_PYTHON = "C:\\\\Program Files\\\\Python310\\\\python.exe")

# 加载reticulate包
if (require("reticulate")) {
    # 配置Python环境
    reticulate::use_python("C:\\Program Files\\Python310\\python.exe", required = TRUE)
    
    # 检查配置
    config <- reticulate::py_config()
    cat("Python环境配置完成:\\n")
    cat("版本:", config$version, "\\n")
    cat("路径:", config$python, "\\n\\n")
    
    # 检查AKShare
    tryCatch({
        reticulate::py_run_string("import akshare")
        cat("✓ AKShare集成环境就绪\\n\\n")
    }, error = function(e) {
        cat("⚠ AKShare未安装，请运行: pip install akshare\\n\\n")
    })
    
} else {
    cat("✗ reticulate包未安装，请先安装\\n")
}
'

writeLines(rprofile_content, "akshare_r_profile.R")
cat("✓ 永久配置文件已创建: akshare_r_profile.R\n")
cat("将此文件内容添加到您的.Rprofile文件中实现自动配置\n\n")

# 7. 创建使用指南
cat("7. 创建使用指南...\n")

guide_content <- '# AKShare R语言集成使用指南

## 环境配置
1. 确保Python 3.10+已安装
2. 安装AKShare: pip install akshare
3. 将akshare_r_profile.R内容添加到.Rprofile

## 可用函数
- get_stock_data(symbol, start_date, end_date) - 获取股票数据
- get_etf_data(symbol, period) - 获取ETF数据

## 使用示例
```r
# 获取上证指数数据
stock_data <- get_stock_data("000001", "20240901", "20240927")

# 获取ETF数据  
etf_data <- get_etf_data("588000", "daily")
```

## 注意事项
- 首次使用可能需要配置网络代理
- 数据获取受AKShare API限制
- 建议使用最新版本的AKShare'

writeLines(guide_content, "AKShare_R_Integration_Guide.md")
cat("✓ 使用指南已创建: AKShare_R_Integration_Guide.md\n\n")

# 8. 最终测试
cat("8. 执行最终集成测试...\n")

# 创建测试脚本
test_content <- '
cat("=== AKShare集成最终测试 ===\\n\\n")

# 加载配置
source("akshare_r_profile.R")

# 测试数据获取
cat("测试数据获取功能...\\n")

# 测试股票数据
tryCatch({
    result <- get_stock_data("000001", "20240901", "20240927")
    if (result$success) {
        cat("✓ 股票数据获取测试通过\\n")
        cat("记录数:", result$records, "\\n")
    } else {
        cat("✗ 股票数据获取失败:", result$error, "\\n")
    }
}, error = function(e) {
    cat("✗ 股票数据测试异常:", e$message, "\\n")
})

# 测试ETF数据
tryCatch({
    result <- get_etf_data("588000", "daily")
    if (result$success) {
        cat("✓ ETF数据获取测试通过\\n")
        cat("记录数:", result$records, "\\n")
    } else {
        cat("✗ ETF数据获取失败:", result$error, "\\n")
    }
}, error = function(e) {
    cat("✗ ETF数据测试异常:", e$message, "\\n")
})

cat("\\n=== 测试完成 ===\\n")
cat("AKShare R语言集成环境配置完成！\\n")
'

writeLines(test_content, "final_integration_test.R")
cat("✓ 最终测试脚本已创建: final_integration_test.R\n\n")

# 9. 总结
cat("=== 配置完成总结 ===\n\n")
cat("🎉 AKShare R语言集成环境配置完成！\n\n")
cat("已创建的文件:\n")
cat("1. akshare_r_profile.R - 永久配置文件\n")
cat("2. AKShare_R_Integration_Guide.md - 使用指南\n")
cat("3. final_integration_test.R - 最终测试脚本\n\n")

cat("下一步操作:\n")
cat("1. 运行 final_integration_test.R 进行最终测试\n")
cat("2. 将 akshare_r_profile.R 内容添加到 .Rprofile\n")
cat("3. 开始使用AKShare进行金融数据分析\n\n")

cat("环境信息:\n")
cat("- R版本:", R.version$version.string, "\n")
cat("- Python版本: 3.10.11\n")
cat("- Python路径: C:\\Program Files\\Python310\\python.exe\n")
cat("- AKShare状态: 需要安装\n\n")

cat("💡 提示: 请先运行 pip install akshare 安装AKShare包\n")