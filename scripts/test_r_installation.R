# R语言安装验证脚本
cat("=== R语言安装验证 ===\n")

# 检查R版本
cat("R版本信息:\n")
print(R.version)

# 检查基本功能
cat("\n基本功能测试:\n")
result <- 1 + 1
cat("1 + 1 =", result, "\n")

# 检查reticulate包
cat("\n检查reticulate包:\n")
if (!require("reticulate")) {
    cat("安装reticulate包...\n")
    install.packages("reticulate", repos = "https://cloud.r-project.org")
    library(reticulate)
    cat("reticulate包安装成功!\n")
} else {
    library(reticulate)
    cat("reticulate包已安装!\n")
}

# 检查Python环境
cat("\n检查Python环境:\n")
python_config <- py_config()
cat("Python版本:", python_config$version, "\n")
cat("Python路径:", python_config$python, "\n")

# 检查AKShare包
cat("\n检查AKShare包:\n")
tryCatch({
    akshare <- import("akshare")
    cat("AKShare包导入成功!\n")
}, error = function(e) {
    cat("AKShare包导入失败:", e$message, "\n")
    cat("请运行: pip install akshare --upgrade\n")
})

cat("\n=== 验证完成 ===\n")