# R语言环境配置脚本
Write-Host "=== R语言环境配置 ===" -ForegroundColor Green
Write-Host ""

# 1. 检查R安装路径
$rPath = "C:\Program Files\R\R-4.5.1\bin"
if (Test-Path $rPath) {
    Write-Host "✅ R安装路径存在: $rPath" -ForegroundColor Green
} else {
    Write-Host "❌ R安装路径不存在: $rPath" -ForegroundColor Red
    Write-Host "请检查R语言是否正确安装"
    exit 1
}

# 2. 检查Python路径
$pythonPath = "C:\Program Files\Python310"
if (Test-Path $pythonPath) {
    Write-Host "✅ Python安装路径存在: $pythonPath" -ForegroundColor Green
} else {
    Write-Host "❌ Python安装路径不存在: $pythonPath" -ForegroundColor Red
    Write-Host "请检查Python是否正确安装"
    exit 1
}

# 3. 临时添加R到PATH（当前会话有效）
Write-Host ""
Write-Host "临时添加R到PATH环境变量..." -ForegroundColor Yellow
$env:PATH = "$rPath;$env:PATH"

# 4. 验证R命令
Write-Host "验证R命令..." -ForegroundColor Yellow
try {
    $rVersion = & "R" "--version" 2>&1
    Write-Host "✅ R命令可用:" -ForegroundColor Green
    $rVersion | Select-Object -First 3
} catch {
    Write-Host "❌ R命令不可用: $_" -ForegroundColor Red
}

# 5. 创建R配置文件
Write-Host ""
Write-Host "创建R配置文件..." -ForegroundColor Yellow
$rProfileContent = @"
# 设置Python路径
Sys.setenv(RETICULATE_PYTHON = "C:/Program Files/Python310/python.exe")

# 设置默认Python版本
Sys.setenv(RETICULATE_PYTHON_ENV = "C:/Program Files/Python310")

# 设置工作目录
setwd("G:/GitHubcodecollection/kronosWithOfficalWebui")

# 加载reticulate包
if (!require("reticulate")) {
    install.packages("reticulate", repos = "https://cloud.r-project.org")
    library(reticulate)
}

# 配置Python环境
cat("=== Python环境配置 ===\n")
cat("Python路径:", Sys.getenv("RETICULATE_PYTHON"), "\n")

# 检查Python可用性
tryCatch({
    py_config()
    cat("✅ Python环境配置成功!\n")
}, error = function(e) {
    cat("❌ Python环境配置失败:", e$message, "\n")
})
"@

$rProfilePath = "$env:USERPROFILE\.Rprofile"
$rProfileContent | Out-File -FilePath $rProfilePath -Encoding UTF8
Write-Host "✅ R配置文件已创建: $rProfilePath" -ForegroundColor Green

# 6. 创建修复脚本
Write-Host ""
Write-Host "创建修复脚本..." -ForegroundColor Yellow
$fixScriptContent = @"
# R语言环境修复脚本
cat("=== R语言环境修复 ===\n")

# 设置Python路径
Sys.setenv(RETICULATE_PYTHON = "C:/Program Files/Python310/python.exe")

# 重新安装reticulate包
cat("重新安装reticulate包...\n")
remove.packages("reticulate")
install.packages("reticulate", repos = "https://cloud.r-project.org")

# 加载reticulate包
library(reticulate)

# 检查Python配置
cat("检查Python配置...\n")
config <- py_config()
cat("Python版本:", config$version, "\n")
cat("Python路径:", config$python, "\n")

# 测试AKShare导入
cat("测试AKShare导入...\n")
tryCatch({
    akshare <- import("akshare")
    cat("✅ AKShare导入成功!\n")
}, error = function(e) {
    cat("❌ AKShare导入失败:", e$message, "\n")
    cat("请运行: pip install akshare --upgrade\n")
})

cat("=== 修复完成 ===\n")
"@

$fixScriptPath = "fix_r_environment.R"
$fixScriptContent | Out-File -FilePath $fixScriptPath -Encoding UTF8
Write-Host "✅ 修复脚本已创建: $fixScriptPath" -ForegroundColor Green

# 7. 创建测试脚本
Write-Host ""
Write-Host "创建测试脚本..." -ForegroundColor Yellow
$testScriptContent = @"
# R语言环境测试脚本
cat("=== R语言环境测试 ===\n")

# 检查R版本
cat("R版本信息:\n")
print(R.version)

# 检查工作目录
cat("工作目录:", getwd(), "\n")

# 检查reticulate包
if (!require("reticulate")) {
    cat("❌ reticulate包未安装\n")
} else {
    cat("✅ reticulate包已安装\n")
    library(reticulate)
    
    # 检查Python配置
    cat("检查Python配置...\n")
    config <- py_config()
    cat("Python版本:", config$version, "\n")
    cat("Python路径:", config$python, "\n")
    
    # 测试基本Python功能
    cat("测试Python功能...\n")
    py_run_string("print('Hello from Python!')")
    
    # 测试AKShare
    cat("测试AKShare...\n")
    tryCatch({
        akshare <- import("akshare")
        cat("✅ AKShare导入成功!\n")
    }, error = function(e) {
        cat("❌ AKShare导入失败:", e$message, "\n")
    })
}

cat("=== 测试完成 ===\n")
"@

$testScriptPath = "test_r_environment.R"
$testScriptContent | Out-File -FilePath $testScriptPath -Encoding UTF8
Write-Host "✅ 测试脚本已创建: $testScriptPath" -ForegroundColor Green

# 8. 提供使用说明
Write-Host ""
Write-Host "=== 使用说明 ===" -ForegroundColor Cyan
Write-Host "1. 运行测试脚本: Rscript test_r_environment.R"
Write-Host "2. 如果测试失败，运行修复脚本: Rscript fix_r_environment.R"
Write-Host "3. 运行AKShare集成测试: Rscript akshare_r_integration.R"
Write-Host ""
Write-Host "注意: R路径已临时添加到当前PowerShell会话" -ForegroundColor Yellow
Write-Host "要永久添加R到PATH，请手动添加到系统环境变量" -ForegroundColor Yellow
Write-Host ""

Write-Host "按任意键运行测试脚本..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# 运行测试脚本
Write-Host "运行测试脚本..." -ForegroundColor Yellow
& "Rscript" "test_r_environment.R"