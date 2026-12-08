# 把仓库根目录的 firmware/ 同步进一键刷工具，保持两边一致。
# 用法：powershell -ExecutionPolicy Bypass -File tools\sync-firmware.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$dst  = Join-Path $PSScriptRoot "flasher\firmware"
$enc  = New-Object Text.UTF8Encoding($false)

foreach ($pack in @("card", "tank")) {
    $src = Join-Path $root "firmware\$pack"
    $out = Join-Path $dst $pack
    if (-not (Test-Path $src)) { Write-Host "跳过 $pack（源目录不存在）"; continue }
    if (-not (Test-Path $out)) { New-Item -ItemType Directory -Force -Path $out | Out-Null }

    Get-ChildItem $src -Filter *.py | ForEach-Object {
        Copy-Item $_.FullName (Join-Path $out $_.Name) -Force
        Write-Host ("  复制 " + $_.Name)
    }

    # manifest.json 沿用旧的（里面记的是芯片型号和自检关键词）
    $mf = Join-Path $out "manifest.json"
    if (-not (Test-Path $mf)) {
        Write-Host "  警告：$pack 缺 manifest.json，刷写时会按代码猜芯片" -ForegroundColor Yellow
    }
    Write-Host "同步完成：$pack -> $out"
}

Write-Host "`n全部完成。" -ForegroundColor Green
