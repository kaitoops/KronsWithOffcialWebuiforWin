# R语言安装程序下载脚本
# 使用PowerShell下载R语言4.4.1 for Windows

Write-Host "🚀 R语言安装程序状态检查..." -ForegroundColor Green

# 检查是否已下载
if (Test-Path "R-installer.exe") {
    $fileSize = (Get-Item "R-installer.exe").Length / 1MB
    Write-Host "✅ R语言安装程序已存在！" -ForegroundColor Green
    Write-Host "文件: R-installer.exe" -ForegroundColor Cyan
    Write-Host "大小: $([math]::Round($fileSize, 2)) MB" -ForegroundColor Cyan
    
    # 提供安装说明
    Write-Host ""
    Write-Host "📋 安装说明:" -ForegroundColor Magenta
    Write-Host "1. 双击运行 'R-installer.exe'" -ForegroundColor White
    Write-Host "2. 选择中文语言" -ForegroundColor White  
    Write-Host "3. 接受许可协议" -ForegroundColor White
    Write-Host "4. 使用默认安装路径" -ForegroundColor White
    Write-Host "5. 完成安装后运行R语言测试" -ForegroundColor White
    
    # 检查文件完整性
    if ($fileSize -gt 80) {
        Write-Host "✅ 文件大小正常，可以安装" -ForegroundColor Green
    } else {
        Write-Host "⚠️ 文件可能不完整，建议重新下载" -ForegroundColor Yellow
    }
} else {
    Write-Host "❌ R语言安装程序不存在" -ForegroundColor Red
    Write-Host "请手动下载R语言安装程序:" -ForegroundColor Yellow
    Write-Host "1. 访问: https://cran.r-project.org/" -ForegroundColor White
    Write-Host "2. 选择 Windows → base → Download R 4.4.1 for Windows" -ForegroundColor White
    Write-Host "3. 下载后运行安装程序" -ForegroundColor White
}

Write-Host ""
Write-Host "🎯 下一步操作:" -ForegroundColor Magenta
Write-Host "1. 双击运行 R-installer.exe 安装R语言" -ForegroundColor White
Write-Host "2. 安装完成后，运行AKShare集成测试脚本" -ForegroundColor White

# 等待用户确认
Write-Host ""
Read-Host "按Enter键退出"