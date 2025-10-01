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

# 2. 临时添加R到PATH
Write-Host "临时添加R到PATH环境变量..." -ForegroundColor Yellow
$env:PATH = "$rPath;$env:PATH"

# 3. 验证R命令
Write-Host "验证R命令..." -ForegroundColor Yellow
$rExe = "$rPath\R.exe"
if (Test-Path $rExe) {
    Write-Host "✅ R.exe文件存在" -ForegroundColor Green
    
    # 使用完整路径运行R命令
    try {
        $rVersion = & $rExe "--version" 2>&1 | Select-Object -First 3
        Write-Host "✅ R命令可用:" -ForegroundColor Green
        $rVersion
    } catch {
        Write-Host "❌ R命令执行失败: $_" -ForegroundColor Red
    }
} else {
    Write-Host "❌ R.exe文件不存在: $rExe" -ForegroundColor Red
}

# 4. 创建简单的R测试脚本
Write-Host "创建R测试脚本..." -ForegroundColor Yellow
$testScriptContent = 'cat("=== R语言测试 ===\n")
cat("R版本信息:\n")
print(R.version)
cat("工作目录:", getwd(), "\n")
cat("✅ R语言环境正常!\n")'

$testScriptContent | Out-File -FilePath "simple_test.R" -Encoding UTF8
Write-Host "✅ 测试脚本已创建" -ForegroundColor Green

# 5. 运行简单测试
Write-Host "运行简单测试..." -ForegroundColor Yellow
$rscriptExe = "$rPath\Rscript.exe"
if (Test-Path $rscriptExe) {
    try {
        & $rscriptExe "simple_test.R"
        Write-Host "✅ Rscript测试成功" -ForegroundColor Green
    } catch {
        Write-Host "❌ Rscript测试失败: $_" -ForegroundColor Red
    }
} else {
    Write-Host "❌ Rscript.exe文件不存在: $rscriptExe" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== 配置完成 ===" -ForegroundColor Cyan
Write-Host "R路径已临时添加到当前会话" -ForegroundColor Yellow
Write-Host "要永久配置，请手动添加以下路径到系统环境变量:" -ForegroundColor Yellow
Write-Host "$rPath" -ForegroundColor White
Write-Host ""
Write-Host "下一步操作:" -ForegroundColor Cyan
Write-Host "1. 运行AKShare集成测试: Rscript akshare_r_integration.R" -ForegroundColor White
Write-Host "2. 如果遇到Python环境问题，请检查Python安装" -ForegroundColor White