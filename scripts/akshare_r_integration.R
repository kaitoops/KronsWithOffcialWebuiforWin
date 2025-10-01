# AKShare R语言集成脚本
# 根据AKShare官方文档：https://akshare.akfamily.xyz/installation.html

# 安装必要的R包
if (!require("reticulate")) {
  install.packages("reticulate")
}

library(reticulate)

# 配置Python环境
cat("🔧 配置Python环境...\n")

# 检查Python是否可用
if (!py_available()) {
  cat("❌ Python环境不可用，请先安装Python\n")
  cat("💡 建议安装Anaconda或Python 3.8+版本\n")
  quit()
}

# 使用本地Python环境
cat("📝 使用本地Python环境...\n")
py_config()

# 检查AKShare是否安装
cat("🔍 检查AKShare安装状态...\n")

tryCatch({
  # 导入AKShare
  ak <- import("akshare")
  cat("✅ AKShare导入成功\n")
}, error = function(e) {
  cat("❌ AKShare导入失败:", e$message, "\n")
  cat("💡 请运行: pip install akshare --upgrade\n")
  quit()
})

# 测试AKShare数据获取函数
test_akshare_functions <- function() {
  cat("\n🚀 开始测试AKShare数据获取功能\n")
  cat("=" * 50, "\n")
  
  test_results <- list()
  
  # 测试1: 股票历史数据
  cat("📊 测试1: 股票历史数据 (000001.SZ)\n")
  tryCatch({
    stock_df <- ak$stock_zh_a_hist(symbol="000001", period="daily", 
                                  start_date="20240901", end_date="20240927",
                                  adjust="hfq")
    if (!is.null(stock_df) && nrow(stock_df) > 0) {
      cat("✅ 成功获取股票历史数据，记录数:", nrow(stock_df), "\n")
      cat("📈 数据列名:", names(stock_df), "\n")
      test_results$stock_hist <- list(success=TRUE, count=nrow(stock_df), data=head(stock_df, 3))
    } else {
      cat("⚠️  股票历史数据为空\n")
      test_results$stock_hist <- list(success=FALSE, count=0, error="数据为空")
    }
  }, error = function(e) {
    cat("❌ 股票历史数据获取失败:", e$message, "\n")
    test_results$stock_hist <- list(success=FALSE, count=0, error=e$message)
  })
  
  # 测试2: 指数历史数据
  cat("\n📈 测试2: 指数历史数据 (sh000001)\n")
  tryCatch({
    index_df <- ak$stock_zh_index_daily(symbol="sh000001")
    if (!is.null(index_df) && nrow(index_df) > 0) {
      cat("✅ 成功获取指数历史数据，记录数:", nrow(index_df), "\n")
      cat("📊 数据列名:", names(index_df), "\n")
      test_results$index_hist <- list(success=TRUE, count=nrow(index_df), data=head(index_df, 3))
    } else {
      cat("⚠️  指数历史数据为空\n")
      test_results$index_hist <- list(success=FALSE, count=0, error="数据为空")
    }
  }, error = function(e) {
    cat("❌ 指数历史数据获取失败:", e$message, "\n")
    test_results$index_hist <- list(success=FALSE, count=0, error=e$message)
  })
  
  # 测试3: ETF数据
  cat("\n💰 测试3: ETF数据 (588000)\n")
  tryCatch({
    # 先尝试股票历史数据API
    etf_df <- ak$stock_zh_a_hist(symbol="588000", period="daily", 
                                start_date="20240901", end_date="20240927",
                                adjust="hfq")
    if (!is.null(etf_df) && nrow(etf_df) > 0) {
      cat("✅ 成功获取ETF数据，记录数:", nrow(etf_df), "\n")
      test_results$etf_data <- list(success=TRUE, count=nrow(etf_df), data=head(etf_df, 3))
    } else {
      cat("⚠️  ETF数据为空，尝试其他方法...\n")
      # 尝试ETF特定API
      tryCatch({
        etf_spot <- ak$fund_etf_spot_em()
        if (!is.null(etf_spot) && nrow(etf_spot) > 0) {
          cat("✅ 成功获取ETF实时数据，记录数:", nrow(etf_spot), "\n")
          test_results$etf_data <- list(success=TRUE, count=nrow(etf_spot), data=head(etf_spot, 3))
        } else {
          cat("❌ ETF数据获取失败\n")
          test_results$etf_data <- list(success=FALSE, count=0, error="ETF数据为空")
        }
      }, error = function(e) {
        cat("❌ ETF数据获取失败:", e$message, "\n")
        test_results$etf_data <- list(success=FALSE, count=0, error=e$message)
      })
    }
  }, error = function(e) {
    cat("❌ ETF数据获取失败:", e$message, "\n")
    test_results$etf_data <- list(success=FALSE, count=0, error=e$message)
  })
  
  # 测试4: 实时数据
  cat("\n📡 测试4: 股票实时数据\n")
  tryCatch({
    spot_df <- ak$stock_zh_a_spot_em()
    if (!is.null(spot_df) && nrow(spot_df) > 0) {
      cat("✅ 成功获取实时数据，记录数:", nrow(spot_df), "\n")
      test_results$realtime_data <- list(success=TRUE, count=nrow(spot_df), data=head(spot_df, 3))
    } else {
      cat("⚠️  实时数据为空\n")
      test_results$realtime_data <- list(success=FALSE, count=0, error="数据为空")
    }
  }, error = function(e) {
    cat("❌ 实时数据获取失败:", e$message, "\n")
    test_results$realtime_data <- list(success=FALSE, count=0, error=e$message)
  })
  
  # 生成测试报告
  cat("\n" + "=" * 50, "\n")
  cat("📋 AKShare R语言集成测试报告\n")
  cat("=" * 50, "\n")
  
  total_tests <- length(test_results)
  successful_tests <- sum(sapply(test_results, function(x) x$success))
  success_rate <- (successful_tests / total_tests) * 100
  
  cat("总测试数:", total_tests, "\n")
  cat("成功数:", successful_tests, "\n")
  cat("成功率:", round(success_rate, 1), "%\n\n")
  
  # 详细结果
  for (test_name in names(test_results)) {
    result <- test_results[[test_name]]
    status <- ifelse(result$success, "✅ 成功", "❌ 失败")
    cat(test_name, ":", status, "\n")
    if (result$success) {
      cat("   记录数:", result$count, "\n")
    } else {
      cat("   错误:", result$error, "\n")
    }
  }
  
  return(test_results)
}

# 数据下载函数（与Python版本对应）
download_data_with_r <- function(symbol, timeframe, start_date, end_date) {
  """
  使用R语言下载金融数据
  
  Args:
    symbol: 标的代码
    timeframe: 时间框架
    start_date: 开始日期
    end_date: 结束日期
    
  Returns:
    数据框或错误信息
  """
  
  cat("📥 下载数据:", symbol, "(", timeframe, ")\n")
  
  tryCatch({
    if (timeframe == "daily") {
      # 日线数据
      if (grepl("^\\d{6}", symbol)) {
        # 股票代码
        df <- ak$stock_zh_a_hist(symbol=symbol, period="daily", 
                                start_date=gsub("-", "", start_date), 
                                end_date=gsub("-", "", end_date),
                                adjust="hfq")
      } else if (grepl("^sh|^sz", symbol)) {
        # 指数代码
        df <- ak$stock_zh_index_daily(symbol=symbol)
      } else {
        # ETF或其他
        df <- ak$stock_zh_a_hist(symbol=symbol, period="daily", 
                                start_date=gsub("-", "", start_date), 
                                end_date=gsub("-", "", end_date),
                                adjust="hfq")
      }
    } else if (timeframe == "1min") {
      # 分钟数据
      df <- ak$stock_zh_a_hist_min_em(symbol=symbol, 
                                     start_date=gsub("-", "", start_date), 
                                     end_date=gsub("-", "", end_date),
                                     period="1", adjust="hfq")
    } else {
      stop("不支持的时间框架:", timeframe)
    }
    
    if (!is.null(df) && nrow(df) > 0) {
      cat("✅ 下载成功，记录数:", nrow(df), "\n")
      return(df)
    } else {
      cat("⚠️  数据为空\n")
      return(NULL)
    }
  }, error = function(e) {
    cat("❌ 下载失败:", e$message, "\n")
    return(NULL)
  })
}

# 主函数
main <- function() {
  cat("🎯 AKShare R语言集成测试\n")
  cat("=" * 50, "\n")
  
  # 测试AKShare功能
  test_results <- test_akshare_functions()
  
  # 如果测试成功，演示数据下载
  successful_tests <- sum(sapply(test_results, function(x) x$success))
  
  if (successful_tests > 0) {
    cat("\n💾 演示数据下载功能...\n")
    
    # 演示下载上证指数数据
    demo_df <- download_data_with_r("000001", "daily", "2024-09-01", "2024-09-27")
    
    if (!is.null(demo_df)) {
      cat("📊 演示数据预览:\n")
      print(head(demo_df))
      
      # 保存数据
      output_file <- "r_akshare_demo_data.csv"
      write.csv(demo_df, output_file, row.names=FALSE)
      cat("💾 数据已保存到:", output_file, "\n")
    }
  }
  
  cat("\n🎉 R语言AKShare集成测试完成\n")
  
  return(test_results)
}

# 运行主函数
if (interactive()) {
  results <- main()
}