# Python环境分析和优化配置脚本
cat("=== Python环境分析报告 ===\n\n")

# 1. 检查所有可用的Python安装
cat("1. 系统Python环境分析:\n")

# 定义可能的Python安装路径
python_paths <- c(
    "C:\\Program Files\\Python310\\python.exe",
    "C:\\Python310\\python.exe",
    "C:\\Python39\\python.exe", 
    "C:\\Python38\\python.exe",
    "C:\\Python37\\python.exe",
    "C:\\Users\\WIN10\\AppData\\Local\\Programs\\Python\\Python310\\python.exe",
    "C:\\Users\\WIN10\\AppData\\Local\\Programs\\Python\\Python39\\python.exe",
    "C:\\Users\\WIN10\\AppData\\Local\\Programs\\Python\\Python38\\python.exe"
)

cat("检查以下Python安装路径:\n")
for (path in python_paths) {
    if (file.exists(path)) {
        cat("✓ 找到: ", path, "\n")
        # 检查版本
        version_cmd <- paste0('"', path, '" --version')
        version_output <- system(version_cmd, intern = TRUE, ignore.stderr = TRUE)
        cat("  版本: ", version_output[1], "\n")
        
        # 检查AKShare安装状态
        akshare_cmd <- paste0('"', path, '" -c "try: import akshare; print(\"✓ AKShare已安装\"); print(\"版本:\", akshare.__version__) except: print(\"✗ AKShare未安装\")"')
        akshare_status <- system(akshare_cmd, intern = TRUE, ignore.stderr = TRUE)
        cat("  AKShare状态: ", akshare_status[1], "\n")
        if (length(akshare_status) > 1) {
            cat("  ", akshare_status[2], "\n")
        }
        cat("\n")
    } else {
        cat("✗ 未找到: ", path, "\n")
    }
}

# 2. 配置reticulate包
cat("2. 配置reticulate包连接最优Python环境...\n")
library(reticulate)

# 按优先级选择Python环境
optimal_python <- NULL
for (path in python_paths) {
    if (file.exists(path)) {
        cat("尝试连接: ", path, "\n")
        tryCatch({
            use_python(path, required = TRUE)
            config <- py_config()
            cat("✓ 连接成功: ", config$version, "\n")
            
            # 检查AKShare可用性
            tryCatch({
                py_run_string("import akshare")
                cat("✓ AKShare可用\n")
                optimal_python <- path
                break
            }, error = function(e) {
                cat("✗ AKShare不可用: ", e$message, "\n")
            })
            
        }, error = function(e) {
            cat("✗ 连接失败: ", e$message, "\n")
        })
        cat("\n")
    }
}

if (!is.null(optimal_python)) {
    cat("3. 最优Python环境选择完成:\n")
    cat("   路径: ", optimal_python, "\n")
    config <- py_config()
    cat("   版本: ", config$version, "\n")
    cat("   AKShare: 可用\n\n")
    
    # 创建永久配置
    rprofile_content <- sprintf("
# AKShare R集成环境配置
library(reticulate)
use_python('%s', required = TRUE)
cat('R-Python集成环境已配置\\n')
cat('Python版本:', py_config()$version, '\\n')
cat('Python路径:', py_config()$python, '\\n\\n')
", optimal_python)
    
    writeLines(rprofile_content, "optimal_python_config.R")
    cat("✓ 最优配置已保存到: optimal_python_config.R\n")
    
} else {
    cat("3. 警告: 未找到合适的Python环境\n")
    cat("   建议安装AKShare到默认Python环境:\n")
    cat("   pip install akshare\n\n")
}

# 4. 创建多环境管理函数
cat("4. 创建多Python环境管理函数...\n")

# 切换Python环境的函数
switch_python <- function(python_path) {
    if (file.exists(python_path)) {
        library(reticulate)
        use_python(python_path, required = TRUE)
        config <- py_config()
        cat("已切换到Python环境:\n")
        cat("路径:", config$python, "\n")
        cat("版本:", config$version, "\n")
        return(TRUE)
    } else {
        cat("错误: Python路径不存在:", python_path, "\n")
        return(FALSE)
    }
}

# 检查当前环境状态的函数
check_python_status <- function() {
    library(reticulate)
    tryCatch({
        config <- py_config()
        cat("当前Python环境:\n")
        cat("路径:", config$python, "\n")
        cat("版本:", config$version, "\n")
        
        # 检查AKShare
        tryCatch({
            py_run_string("import akshare")
            cat("AKShare状态: ✓ 可用\n")
        }, error = function(e) {
            cat("AKShare状态: ✗ 不可用\n")
        })
        
    }, error = function(e) {
        cat("Python环境状态: ✗ 未配置\n")
    })
}

cat("✓ 环境管理函数创建完成\n\n")

# 5. 使用建议
cat("5. 多Python环境使用建议:\n")
cat("• 使用 switch_python() 函数切换不同Python环境\n")
cat("• 使用 check_python_status() 检查当前环境状态\n")
cat("• 将 optimal_python_config.R 内容添加到 .Rprofile 实现自动配置\n")
cat("• 为不同项目选择最合适的Python版本\n\n")

# 6. 测试当前配置
cat("6. 测试当前配置...\n")
check_python_status()

cat("\n=== 分析完成 ===\n")
cat("您的多Python环境已分析完成，建议使用最优配置进行AKShare集成。\n")