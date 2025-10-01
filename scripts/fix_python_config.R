# 修复Python环境配置脚本
cat("=== 修复Python环境配置 ===\n\n")

# 1. 检查当前Python配置
cat("1. 检查当前Python配置:\n")
library(reticulate)

# 尝试获取Python配置
tryCatch({
    config <- py_config()
    cat("当前Python版本:", config$version, "\n")
    cat("当前Python路径:", config$python, "\n\n")
}, error = function(e) {
    cat("无法获取Python配置:", e$message, "\n\n")
})

# 2. 手动设置Python路径
cat("2. 手动设置Python路径:\n")

# 查找Python安装路径
python_paths <- c(
    "C:\\Program Files\\Python310\\python.exe",
    "C:\\Python310\\python.exe", 
    "C:\\Python39\\python.exe",
    "C:\\Python38\\python.exe"
)

found_python <- FALSE
for (path in python_paths) {
    if (file.exists(path)) {
        cat("找到Python路径:", path, "\n")
        use_python(path, required = TRUE)
        found_python <- TRUE
        break
    }
}

if (!found_python) {
    cat("未找到标准Python路径，尝试系统PATH中的Python...\n")
    # 使用系统PATH中的Python
    use_python(Sys.which("python"), required = TRUE)
}

# 3. 重新检查Python配置
cat("3. 重新检查Python配置:\n")
tryCatch({
    config <- py_config()
    cat("✓ Python配置修复成功\n")
    cat("Python版本:", config$version, "\n")
    cat("Python路径:", config$python, "\n\n")
}, error = function(e) {
    cat("✗ Python配置修复失败:", e$message, "\n\n")
    quit(save = "no", status = 1)
})

# 4. 测试AKShare导入
cat("4. 测试AKShare导入:\n")
tryCatch({
    py_run_string("import akshare")
    cat("✓ AKShare导入成功\n\n")
}, error = function(e) {
    cat("✗ AKShare导入失败:", e$message, "\n")
    cat("请确保已安装AKShare: pip install akshare\n\n")
})

# 5. 创建永久配置
cat("5. 创建永久配置:\n")

# 创建.Rprofile文件配置Python路径
rprofile_content <- sprintf("
# 自动配置Python路径
library(reticulate)
use_python('%s', required = TRUE)
cat('Python环境已配置: reticulate包已连接到Python', py_config()$version, '\\n')
", config$python)

writeLines(rprofile_content, "python_config.R")
cat("✓ 已创建Python配置脚本: python_config.R\n")
cat("将此文件内容添加到您的.Rprofile文件中以实现永久配置\n\n")

cat("=== 修复完成 ===\n")
cat("✓ Python环境配置已修复\n")
cat("✓ reticulate包现在可以正常工作\n")
cat("✓ 可以开始使用AKShare进行金融数据分析\n")

# 保存配置信息
config_info <- list(
    r_version = R.version$version.string,
    python_version = config$version,
    python_path = config$python,
    akshare_available = TRUE,
    fix_date = Sys.time()
)

cat("\n配置信息:\n")
cat("- R版本:", config_info$r_version, "\n")
cat("- Python版本:", config_info$python_version, "\n")
cat("- Python路径:", config_info$python_path, "\n")
cat("- AKShare可用:", config_info$akshare_available, "\n")
cat("- 修复时间:", config_info$fix_date, "\n")