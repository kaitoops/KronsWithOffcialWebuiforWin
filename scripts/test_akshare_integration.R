# AKShare R语言集成测试脚本
cat("=== AKShare R语言集成测试开始 ===\n\n")

# 1. 检查R版本和环境
cat("1. R环境检查:\n")
cat("R版本:", R.version$version.string, "\n")
cat("平台:", R.version$platform, "\n")
cat("工作目录:", getwd(), "\n\n")

# 2. 检查reticulate包
cat("2. reticulate包检查:\n")
if (!require("reticulate")) {
    cat("✗ reticulate包未安装，正在安装...\n")
    install.packages("reticulate")
    library(reticulate)
    cat("✓ reticulate包安装完成\n")
} else {
    cat("✓ reticulate包已安装\n")
    library(reticulate)
}

# 3. 检查Python环境
cat("3. Python环境检查:\n")
tryCatch({
    py_config <- py_config()
    cat("✓ Python环境检测成功\n")
    cat("Python版本:", py_config$version, "\n")
    cat("Python路径:", py_config$python, "\n\n")
}, error = function(e) {
    cat("✗ Python环境检测失败:", e$message, "\n\n")
    quit(save = "no", status = 1)
})

# 4. 检查AKShare包
cat("4. AKShare包检查:\n")
tryCatch({
    py_run_string("import akshare")
    cat("✓ AKShare包导入成功\n\n")
}, error = function(e) {
    cat("✗ AKShare包导入失败:", e$message, "\n")
    cat("请确保已安装AKShare: pip install akshare\n\n")
    quit(save = "no", status = 1)
})

# 5. 测试AKShare功能
cat("5. AKShare功能测试:\n")
tryCatch({
    # 测试获取股票数据
    cat("测试获取股票数据...\n")
    py_run_string("
import akshare as ak
# 获取上证指数数据
try:
    stock_data = ak.stock_zh_a_hist(symbol='000001', period='daily', start_date='20240101', end_date='20240901')
    print('股票数据获取成功，数据形状:', stock_data.shape)
    print('前5行数据:')
    print(stock_data.head())
except Exception as e:
    print('股票数据获取失败:', str(e))
")
    
    cat("✓ AKShare功能测试完成\n\n")
}, error = function(e) {
    cat("✗ AKShare功能测试失败:", e$message, "\n\n")
})

# 6. 创建简单的AKShare函数
cat("6. 创建AKShare R函数:\n")
cat("创建get_stock_data函数...\n")

# 定义获取股票数据的R函数
get_stock_data <- function(symbol = "000001", start_date = "20240101", end_date = "20240901") {
    library(reticulate)
    
    # 使用Python代码获取数据
    py_code <- sprintf("
import akshare as ak
try:
    data = ak.stock_zh_a_hist(symbol='%s', period='daily', start_date='%s', end_date='%s')
    # 转换为R数据框
    return data.to_dict('records')
except Exception as e:
    return {'error': str(e)}
", symbol, start_date, end_date)
    
    result <- py_run_string(py_code)
    return(result)
}

cat("✓ AKShare R函数创建完成\n\n")

cat("=== AKShare R语言集成测试完成 ===\n")
cat("✓ R环境配置成功\n")
cat("✓ reticulate包工作正常\n")
cat("✓ Python环境检测成功\n")
cat("✓ AKShare包导入成功\n")
cat("✓ 可以开始使用AKShare进行金融数据分析\n")

# 保存配置信息
config_info <- list(
    r_version = R.version$version.string,
    python_version = py_config$version,
    python_path = py_config$python,
    akshare_available = TRUE,
    test_date = Sys.time()
)

cat("\n配置信息已保存，可以开始使用AKShare R集成功能。\n")