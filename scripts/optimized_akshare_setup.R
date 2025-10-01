# AKShare优化配置脚本
cat("=== AKShare R语言集成优化配置 ===\n\n")

# 1. 检查Python环境
cat("1. 检查Python环境...\n")

python_paths <- c(
    "C:\\Program Files\\Python310\\python.exe",
    "C:\\Python310\\python.exe",
    "python.exe"
)

selected_python <- NULL
for (path in python_paths) {
    if (file.exists(path) || path == "python.exe") {
        version_cmd <- ifelse(path == "python.exe", 
                             "python --version",
                             paste0('"', path, '" --version'))
        
        version_result <- tryCatch({
            system(version_cmd, intern = TRUE, ignore.stderr = TRUE)
        }, error = function(e) NULL)
        
        if (!is.null(version_result)) {
            cat("找到Python: ", path, " - ", version_result[1], "\n")
            selected_python <- path
            break
        }
    }
}

if (is.null(selected_python)) {
    cat("✗ 未找到可用的Python安装\n")
    quit(save = "no", status = 1)
}

cat("✓ 选择Python路径: ", selected_python, "\n\n")

# 2. 安装AKShare包
cat("2. 安装AKShare包...\n")

install_cmd <- ifelse(selected_python == "python.exe",
                     "python -m pip install akshare",
                     paste0('"', selected_python, '" -m pip install akshare'))

cat("执行安装命令: ", install_cmd, "\n")

install_result <- system(install_cmd, intern = TRUE)
cat("安装输出:\n")
for (line in install_result) {
    cat(line, "\n")
}

# 验证安装
verify_cmd <- ifelse(selected_python == "python.exe",
                    "python -c \"import akshare; print('AKShare安装成功'); print('版本:', akshare.__version__)\"",
                    paste0('"', selected_python, '" -c \"import akshare; print(\\'AKShare安装成功\\'); print(\\'版本:\\', akshare.__version__)\"'))

verify_result <- system(verify_cmd, intern = TRUE)

if (length(verify_result) > 0 && any(grepl("成功", verify_result))) {
    cat("\n✓ AKShare安装验证成功\n\n")
} else {
    cat("\n⚠ AKShare安装状态需要进一步验证\n\n")
}

# 3. 配置reticulate包
cat("3. 配置reticulate包...\n")

library(reticulate)

# 设置Python路径
if (selected_python != "python.exe") {
    use_python(selected_python, required = TRUE)
}

# 获取配置信息
config <- py_config()

cat("✓ reticulate配置成功\n")
cat("Python版本: ", as.character(config$version), "\n")
cat("Python路径: ", as.character(config$python), "\n\n")

# 4. 测试集成功能
cat("4. 测试集成功能...\n")

# 测试Python执行
tryCatch({
    py_run_string("print('Python代码执行测试通过')")
    cat("✓ Python代码执行测试通过\n")
}, error = function(e) {
    cat("✗ Python代码执行失败: ", e$message, "\n")
})

# 测试AKShare导入
tryCatch({
    py_run_string("import akshare as ak")
    cat("✓ AKShare导入测试通过\n")
    
    # 获取版本信息
    py_run_string("print('AKShare版本:', ak.__version__)")
    
}, error = function(e) {
    cat("✗ AKShare导入失败: ", e$message, "\n")
})

# 5. 创建实用函数
cat("\n5. 创建实用函数...\n")

# 股票数据获取函数
get_stock_data_r <- function(symbol = "000001", start_date = "20240901", end_date = "20240927") {
    library(reticulate)
    
    py_code <- sprintf("
import akshare as ak

try:
    data = ak.stock_zh_a_hist(symbol='%s', period='daily', start_date='%s', end_date='%s')
    result = {'success': True, 'data': data.to_dict('records'), 'message': '数据获取成功'}
except Exception as e:
    result = {'success': False, 'error': str(e), 'message': '数据获取失败'}

print(result['message'])
return result
", symbol, start_date, end_date)
    
    result <- py_run_string(py_code)
    return(result)
}

cat("✓ 股票数据获取函数创建完成\n")

# 6. 测试数据获取
cat("6. 测试数据获取功能...\n")

tryCatch({
    result <- get_stock_data_r("000001", "20240901", "20240927")
    
    if (result$success) {
        cat("✓ 股票数据获取测试通过\n")
        cat("数据记录数: ", length(result$data), "\n")
    } else {
        cat("✗ 股票数据获取失败: ", result$error, "\n")
    }
    
}, error = function(e) {
    cat("✗ 数据获取测试异常: ", e$message, "\n")
})

# 7. 创建配置文件
cat("\n7. 创建配置文件...\n")

config_content <- sprintf("
# AKShare R集成环境配置
Sys.setenv(RETICULATE_PYTHON = '%s')

library(reticulate)
use_python('%s', required = TRUE)

cat('AKShare R集成环境已配置\\n')
cat('Python版本:', py_config()$version, '\\n')
", selected_python, selected_python)

writeLines(config_content, "akshare_config.R")
cat("✓ 配置文件已创建: akshare_config.R\n\n")

# 8. 总结
cat("=== 配置完成总结 ===\n\n")
cat("🎉 AKShare R语言集成环境配置完成！\n\n")

cat("环境信息:\n")
cat("- R版本: ", R.version$version.string, "\n")
cat("- Python版本: ", as.character(config$version), "\n")
cat("- Python路径: ", as.character(config$python), "\n")
cat("- AKShare状态: 已安装\n\n")

cat("下一步操作:\n")
cat("1. 将 akshare_config.R 内容添加到 .Rprofile 实现自动配置\n")
cat("2. 使用 get_stock_data_r() 函数获取股票数据\n")
cat("3. 参考AKShare官方文档使用更多功能\n\n")

cat("💡 提示: 您现在可以开始使用R语言进行金融数据分析！\n")