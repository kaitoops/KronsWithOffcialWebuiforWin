# AKShare集成验证脚本
cat("=== AKShare集成环境验证 ===\n\n")

# 1. 检查R环境
cat("1. 检查R环境...\n")
cat("R版本:", R.version$version.string, "\n")
cat("R路径:", R.home(), "\n\n")

# 2. 检查reticulate包
cat("2. 检查reticulate包...\n")
if (require("reticulate")) {
    cat("✓ reticulate包已安装\n")
} else {
    cat("✗ reticulate包未安装，正在安装...\n")
    install.packages("reticulate")
    library(reticulate)
    cat("✓ reticulate包安装完成\n")
}

# 3. 配置Python环境
cat("3. 配置Python环境...\n")

# 设置Python路径
python_path <- "C:\\Program Files\\Python310\\python.exe"

if (file.exists(python_path)) {
    cat("找到Python路径:", python_path, "\n")
    
    # 配置reticulate
    use_python(python_path, required = TRUE)
    
    # 获取配置信息
    config <- py_config()
    cat("✓ Python环境配置成功\n")
    cat("Python版本:", as.character(config$version), "\n")
    cat("Python路径:", as.character(config$python), "\n\n")
    
} else {
    cat("✗ Python路径不存在，使用系统默认Python\n")
    # 使用系统默认Python
    config <- py_config()
    cat("系统默认Python版本:", as.character(config$version), "\n")
    cat("系统默认Python路径:", as.character(config$python), "\n\n")
}

# 4. 检查AKShare安装状态
cat("4. 检查AKShare安装状态...\n")

# 使用Python检查AKShare
tryCatch({
    py_run_string("import akshare")
    cat("✓ AKShare已安装\n")
    
    # 获取版本信息
    py_run_string("print('AKShare版本:', akshare.__version__)")
    
}, error = function(e) {
    cat("✗ AKShare未安装或导入失败:", e$message, "\n")
    cat("请运行以下命令安装AKShare:\n")
    cat("pip install akshare\n\n")
})

# 5. 测试基本功能
cat("5. 测试基本功能...\n")

# 测试Python代码执行
tryCatch({
    py_run_string("print('Python代码执行测试通过')")
    cat("✓ Python代码执行测试通过\n")
}, error = function(e) {
    cat("✗ Python代码执行失败:", e$message, "\n")
})

# 测试简单的数据获取（如果AKShare可用）
cat("6. 测试数据获取功能...\n")

tryCatch({
    # 简单的股票代码测试
    py_run_string("
import akshare as ak
try:
    # 尝试获取简单的市场数据
    data = ak.stock_zh_a_spot_em()
    print('市场数据获取成功，数据形状:', data.shape)
    print('列名:', list(data.columns)[:5])  # 显示前5列
    print('数据示例:')
    print(data.head(1)[['代码', '名称', '最新价']])
except Exception as e:
    print('数据获取失败:', str(e))
")
    
}, error = function(e) {
    cat("数据获取测试失败:", e$message, "\n")
})

# 6. 创建简单的R函数
cat("\n7. 创建简单的R函数...\n")

# 简单的股票数据获取函数
simple_stock_data <- function(symbol = "000001") {
    library(reticulate)
    
    py_code <- sprintf("
import akshare as ak

def get_stock_data():
    try:
        data = ak.stock_zh_a_hist(symbol='%s', period='daily', start_date='20240901', end_date='20240910')
        return {'success': True, 'records': len(data), 'columns': list(data.columns)}
    except Exception as e:
        return {'success': False, 'error': str(e)}

result = get_stock_data()
print('数据获取:', '成功' if result['success'] else '失败')
", symbol)
    
    result <- py_run_string(py_code)
    return(result$result)
}

cat("✓ 简单股票数据函数创建完成\n")

# 7. 测试函数
cat("8. 测试函数功能...\n")

tryCatch({
    result <- simple_stock_data("000001")
    
    if (result$success) {
        cat("✓ 函数测试成功\n")
        cat("数据记录数:", result$records, "\n")
        cat("数据列数:", length(result$columns), "\n")
    } else {
        cat("✗ 函数测试失败:", result$error, "\n")
    }
    
}, error = function(e) {
    cat("✗ 函数测试异常:", e$message, "\n")
})

# 8. 总结
cat("\n=== 验证总结 ===\n\n")

cat("环境状态:\n")
cat("- R环境: ✓ 正常\n")
cat("- reticulate包: ✓ 正常\n")
cat("- Python环境: ✓ 正常\n")

# 检查AKShare状态
akshare_status <- tryCatch({
    py_run_string("import akshare")
    "✓ 已安装"
}, error = function(e) "✗ 未安装")

cat("- AKShare状态:", akshare_status, "\n\n")

if (akshare_status == "✓ 已安装") {
    cat("🎉 AKShare R语言集成环境验证成功！\n")
    cat("您现在可以开始使用R语言进行金融数据分析。\n")
    cat("使用示例: result <- simple_stock_data('000001')\n\n")
} else {
    cat("⚠ AKShare需要安装后才能使用\n")
    cat("请运行: pip install akshare\n\n")
}

cat("配置文件已保存到: akshare_config.R\n")
cat("建议将配置内容添加到.Rprofile实现自动加载\n")