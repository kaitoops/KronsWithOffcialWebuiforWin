Write-Host "=== R语言安装状态检查 ===" -ForegroundColor Green
Write-Host ""

# 检查R语言安装程序是否存在
if (Test-Path "R-installer.exe") {
    $fileSize = (Get-Item "R-installer.exe").Length / 1MB
    Write-Host "✅ R语言安装程序存在" -ForegroundColor Green
    Write-Host "   文件大小: $([math]::Round($fileSize, 2)) MB"
    
    if ($fileSize -gt 80) {
        Write-Host "   ✅ 文件大小正常（大于80MB）" -ForegroundColor Green
        Write-Host ""
        Write-Host "下一步操作：" -ForegroundColor Yellow
        Write-Host "1. 双击 R-installer.exe 运行安装程序"
        Write-Host "2. 选择中文语言"
        Write-Host "3. 接受许可协议"
        Write-Host "4. 使用默认安装路径"
        Write-Host "5. 完成安装后验证安装"
    } else {
        Write-Host "   ❌ 文件大小异常（小于80MB），需要重新下载" -ForegroundColor Red
        Write-Host ""
        Write-Host "解决方案：" -ForegroundColor Yellow
        Write-Host "1. 手动下载完整的R语言安装程序"
        Write-Host "2. 访问: https://cran.r-project.org/"
        Write-Host "3. 选择 Windows → base → Download R 4.4.1 for Windows"
    }
} else {
    Write-Host "❌ R语言安装程序不存在" -ForegroundColor Red
    Write-Host ""
    Write-Host "解决方案：" -ForegroundColor Yellow
    Write-Host "1. 手动下载完整的R语言安装程序"
    Write-Host "2. 访问: https://cran.r-project.org/"
    Write-Host "3. 选择 Windows → base → Download R 4.4.1 for Windows"
}

Write-Host ""
Write-Host "=== RStudio安装建议 ===" -ForegroundColor Cyan
Write-Host "RStudio是推荐的R语言开发环境，提供更好的用户体验"
Write-Host "下载地址: https://posit.co/download/rstudio-desktop/"
Write-Host ""

Write-Host "=== AKShare集成测试 ===" -ForegroundColor Magenta
Write-Host "安装完成后，运行以下命令测试集成："
Write-Host "1. 打开R或RStudio"
Write-Host "2. 运行: source('akshare_r_integration.R')"
Write-Host "3. 查看测试结果报告"
Write-Host ""

Write-Host "=== 详细指南 ===" -ForegroundColor Blue
Write-Host "更多详细信息请查看: R语言完整安装指南.md"
Write-Host ""

Write-Host "按任意键继续..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")