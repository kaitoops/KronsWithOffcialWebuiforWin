# 简单的R环境配置脚本
Write-Host "Starting R environment setup..." -ForegroundColor Green

# 检查R安装路径
$rPath = "C:\Program Files\R\R-4.5.1\bin"
if (Test-Path $rPath) {
    Write-Host "✓ R installation path found: $rPath" -ForegroundColor Green
} else {
    Write-Host "✗ R installation path not found" -ForegroundColor Red
    exit 1
}

# 临时添加R路径到PATH
$env:PATH = "$rPath;" + $env:PATH
Write-Host "✓ R path temporarily added to PATH" -ForegroundColor Green

# 验证R命令
Write-Host "Verifying R command..." -ForegroundColor Yellow
$rVersion = cmd /c "R --version" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ R command verified successfully" -ForegroundColor Green
    Write-Host $rVersion
} else {
    Write-Host "✗ R command verification failed" -ForegroundColor Red
    exit 1
}

# 验证Rscript命令
Write-Host "Verifying Rscript command..." -ForegroundColor Yellow
$rscriptTest = cmd /c "Rscript -e \"print('Rscript test successful')\"" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Rscript command verified successfully" -ForegroundColor Green
    Write-Host $rscriptTest
} else {
    Write-Host "✗ Rscript command verification failed" -ForegroundColor Red
    exit 1
}

# 创建简单的测试脚本
$testScript = @'
# Simple R environment test
cat("=== R Environment Test ===\n")

# Check R version
cat("1. R Version:\n")
print(R.version)
cat("\n")

# Check working directory
cat("2. Current Directory:\n")
print(getwd())
cat("\n")

# Check installed packages
cat("3. Installed Packages:\n")
installed_packages <- installed.packages()[,1]
cat("Number of packages:", length(installed_packages), "\n")
if (length(installed_packages) > 0) {
    cat("First 5 packages:", paste(head(installed_packages, 5), collapse=", "), "\n")
}
cat("\n")

# Check reticulate package
cat("4. reticulate package check:\n")
if ("reticulate" %in% installed_packages) {
    cat("✓ reticulate package is installed\n")
    
    # Try to load reticulate
    tryCatch({
        library(reticulate)
        cat("✓ reticulate loaded successfully\n")
        
        # Check Python environment
        cat("Python environment check:\n")
        py_config <- tryCatch({
            py_config()
        }, error = function(e) {
            cat("✗ Cannot get Python config:", e$message, "\n")
            return(NULL)
        })
        
        if (!is.null(py_config)) {
            cat("✓ Python environment detected\n")
            cat("Python version:", py_config$version, "\n")
            cat("Python path:", py_config$python, "\n")
        }
        
    }, error = function(e) {
        cat("✗ reticulate loading failed:", e$message, "\n")
    })
    
} else {
    cat("✗ reticulate package not installed\n")
    cat("Run: install.packages('reticulate')\n")
}

cat("=== Test Complete ===\n")
'@

Set-Content -Path "simple_test.R" -Value $testScript
Write-Host "✓ Test script created: simple_test.R" -ForegroundColor Green

# 运行测试脚本
Write-Host "Running R environment test..." -ForegroundColor Yellow
$testResult = & "Rscript" "simple_test.R" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ R environment test successful" -ForegroundColor Green
    Write-Host $testResult
} else {
    Write-Host "✗ R environment test failed" -ForegroundColor Red
    Write-Host $testResult
}

Write-Host "`n=== Setup Complete ===" -ForegroundColor Green
Write-Host "R environment is ready for AKShare integration." -ForegroundColor Green