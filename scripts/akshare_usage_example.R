# AKShare R语言集成使用示例

# 加载配置（首次使用需要运行）
library(reticulate)
use_python("C:\Program Files\Python310\python.exe", required = TRUE)

# 示例1: 获取股票历史数据
cat("示例1: 获取上证指数历史数据\n")
stock_data <- get_stock_history("000001", "20240901", "20240910")
if (stock_data$success) {
    cat("数据获取成功，记录数:", stock_data$records, "\n")
    # 查看数据结构
    cat("数据列名:", paste(stock_data$columns, collapse = ", "), "\n\n")
}

# 示例2: 获取ETF数据
cat("示例2: 获取ETF数据\n")
etf_data <- get_etf_data("588000")
if (etf_data$success) {
    cat("ETF数据获取成功，记录数:", etf_data$records, "\n\n")
}

cat("🎉 AKShare R语言集成使用示例完成！\n")

