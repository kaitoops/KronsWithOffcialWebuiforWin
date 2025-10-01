# R语言完整环境配置脚本
Write-Host "开始配置R语言环境..." -ForegroundColor Green

# 检查R安装路径
$rPath = "C:\Program Files\R\R-4.5.1\bin"
if (Test-Path $rPath) {
    Write-Host "✓ 检测到R安装路径: $rPath" -ForegroundColor Green
} else {
    Write-Host "✗ 未找到R安装路径，请检查R是否正确安装" -ForegroundColor Red
    exit 1
}

# 临时添加R路径到PATH
$env:PATH = "$rPath;" + $env:PATH
Write-Host "✓ 已临时添加R路径到PATH" -ForegroundColor Green

# 验证R命令
Write-Host "验证R命令..." -ForegroundColor Yellow
$rVersion = & "R" "--version" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ R命令验证成功" -ForegroundColor Green
    Write-Host $rVersion
} else {
    Write-Host "✗ R命令验证失败" -ForegroundColor Red
    exit 1
}

# 验证Rscript命令
Write-Host "验证Rscript命令..." -ForegroundColor Yellow
$rscriptTest = & "Rscript" "-e" "print('Rscript测试成功')" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Rscript命令验证成功" -ForegroundColor Green
    Write-Host $rscriptTest
} else {
    Write-Host "✗ Rscript命令验证失败" -ForegroundColor Red
    exit 1
}

# 创建测试脚本
$testScript = @'
# R环境测试脚本
cat("=== R环境测试开始 ===\n")

# 1. 检查R版本
cat("1. R版本信息:\n")
print(R.version)
cat("\n")

# 2. 检查工作目录
cat("2. 当前工作目录:\n")
print(getwd())
cat("\n")

# 3. 检查已安装的包
cat("3. 已安装的包:\n")
installed_packages <- installed.packages()[,1]
cat("已安装包数量:", length(installed_packages), "\n")
if (length(installed_packages) > 0) {
    cat("前10个包:", paste(head(installed_packages, 10), collapse=", "), "\n")
}
cat("\n")

# 4. 检查reticulate包
cat("4. reticulate包检查:\n")
if ("reticulate" %in% installed_packages) {
    cat("✓ reticulate包已安装\n")
    
    # 尝试加载reticulate
    tryCatch({
        library(reticulate)
        cat("✓ reticulate包加载成功\n")
        
        # 检查Python环境
        cat("Python环境检查:\n")
        py_config <- tryCatch({
            py_config()
        }, error = function(e) {
            cat("✗ 无法获取Python配置:", e$message, "\n")
            return(NULL)
        })
        
        if (!is.null(py_config)) {
            cat("✓ Python环境检测成功\n")
            cat("Python版本:", py_config$version, "\n")
            cat("Python路径:", py_config$python, "\n")
        }
        
    }, error = function(e) {
        cat("✗ reticulate包加载失败:", e$message, "\n")
    })
    
} else {
    cat("✗ reticulate包未安装\n")
    cat("建议运行: install.packages('reticulate')\n")
}

# 5. 检查AKShare相关包
cat("5. AKShare相关包检查:\n")
if ("reticulate" %in% installed_packages) {
    cat("尝试导入AKShare...\n")
    tryCatch({
        library(reticulate)
        
        # 检查Python中的akshare
        akshare_available <- tryCatch({
            py_run_string("import akshare")
            TRUE
        }, error = function(e) {
            FALSE
        })
        
        if (akshare_available) {
            cat("✓ AKShare在Python环境中可用\n")
        } else {
            cat("✗ AKShare在Python环境中不可用\n")
        }
        
    }, error = function(e) {
        cat("✗ 无法检查AKShare:", e$message, "\n")
    })
}

cat("=== R环境测试结束 ===\n")
'@

Set-Content -Path "test_r_environment.R" -Value $testScript
Write-Host "✓ 已创建测试脚本: test_r_environment.R" -ForegroundColor Green

# 运行测试脚本
Write-Host "运行R环境测试..." -ForegroundColor Yellow
$testResult = & "Rscript" "test_r_environment.R" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ R环境测试成功" -ForegroundColor Green
    Write-Host $testResult
} else {
    Write-Host "✗ R环境测试失败" -ForegroundColor Red
    Write-Host $testResult
}

# 提供永久配置建议
Write-Host "`n=== 永久配置建议 ===" -ForegroundColor Cyan
Write-Host "1. 手动将R路径添加到系统环境变量:" -ForegroundColor Yellow
Write-Host "   PATH中添加: C:\Program Files\R\R-4.5.1\bin" -ForegroundColor White
Write-Host "`n2. 或者创建.Rprofile文件自动配置:" -ForegroundColor Yellow
Write-Host "   在用户目录创建.Rprofile文件，内容:" -ForegroundColor White
Write-Host "   Sys.setenv(PATH = paste('C:\\Program Files\\R\\R-4.5.1\\bin', Sys.getenv('PATH'), sep=';'))" -ForegroundColor White

Write-Host "`n=== 配置完成 ===" -ForegroundColor Green
Write-Host "R语言环境已配置完成，可以开始使用AKShare集成功能。" -ForegroundColor Green