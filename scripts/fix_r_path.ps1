# 修复R语言路径配置脚本
Write-Host "=== R语言路径配置修复 ===" -ForegroundColor Green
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
try {
    $rVersion = R --version 2>&1 | Select-Object -First 3
    Write-Host "✅ R命令可用:" -ForegroundColor Green
    $rVersion
} catch {
    Write-Host "❌ R命令不可用: $_" -ForegroundColor Red
}

# 4. 创建简单的R测试脚本
Write-Host "创建R测试脚本..." -ForegroundColor Yellow
$testScript = @'
cat("=== R语言测试 ===\n")
cat("R版本信息:\n")
print(R.version)
cat("工作目录:", getwd(), "\n")
cat("✅ R语言环境正常!\n")
'@

$testScript | Out-File -FilePath "simple_test.R" -Encoding UTF8

# 5. 运行简单测试
Write-Host "运行简单测试..." -ForegroundColor Yellow
try {
    Rscript simple_test.R
} catch {
    Write-Host "❌ Rscript测试失败: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== 配置完成 ===" -ForegroundColor Cyan
Write-Host "R路径已临时添加到当前会话" -ForegroundColor Yellow
Write-Host "要永久配置，请手动添加以下路径到系统环境变量:" -ForegroundColor Yellow
Write-Host "$rPath" -ForegroundColor White
Write-Host ""