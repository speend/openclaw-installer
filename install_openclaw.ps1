#Requires -RunAsAdministrator
# ============================================================
#  OpenClaw (龙虾AI) Windows 一键安装脚本
#  适用系统: Windows 10 (需 WSL2) / Windows 11
#  运行方式: 右键 -> 以管理员身份运行 PowerShell -> 执行本脚本
# ============================================================

$ErrorActionPreference = "Stop"
$Host.UI.RawUI.WindowTitle = "OpenClaw Installer"

function Write-Step {
    param([string]$msg)
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "  $msg" -ForegroundColor Yellow
    Write-Host "========================================`n" -ForegroundColor Cyan
}

function Test-CommandExists {
    param([string]$cmd)
    return [bool](Get-Command $cmd -ErrorAction SilentlyContinue)
}

# ----------------------------------------------------------
# 0. 设置执行策略
# ----------------------------------------------------------
Write-Step "步骤 0/6: 设置 PowerShell 执行策略"
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
Write-Host "[OK] 执行策略已设置为 RemoteSigned" -ForegroundColor Green

# ----------------------------------------------------------
# 1. 检查并安装 Git
# ----------------------------------------------------------
Write-Step "步骤 1/6: 检查 Git"
if (Test-CommandExists "git") {
    $gitVer = git --version
    Write-Host "[OK] Git 已安装: $gitVer" -ForegroundColor Green
} else {
    Write-Host "[...] 正在安装 Git..." -ForegroundColor Yellow
    winget install Git.Git --accept-source-agreements --accept-package-agreements
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    Write-Host "[OK] Git 安装完成" -ForegroundColor Green
}

# ----------------------------------------------------------
# 2. 检查并安装 Node.js v22 LTS
# ----------------------------------------------------------
Write-Step "步骤 2/6: 检查 Node.js"
$nodeOK = $false
if (Test-CommandExists "node") {
    $nodeVer = node --version
    if ($nodeVer -match "^v22\.") {
        Write-Host "[OK] Node.js 已安装: $nodeVer" -ForegroundColor Green
        $nodeOK = $true
    } else {
        Write-Host "[!] 检测到 Node.js $nodeVer, 需要 v22 LTS" -ForegroundColor Yellow
    }
}
if (-not $nodeOK) {
    Write-Host "[...] 正在安装 Node.js v22 LTS..." -ForegroundColor Yellow
    winget install OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    Write-Host "[OK] Node.js v22 LTS 安装完成" -ForegroundColor Green
}

# ----------------------------------------------------------
# 3. 设置 npm 镜像 (国内加速)
# ----------------------------------------------------------
Write-Step "步骤 3/6: 配置 npm 国内镜像"
npm config set registry https://registry.npmmirror.com
Write-Host "[OK] npm 镜像已设置为 npmmirror (国内加速)" -ForegroundColor Green

# ----------------------------------------------------------
# 4. 安装 OpenClaw
# ----------------------------------------------------------
Write-Step "步骤 4/6: 安装 OpenClaw (龙虾AI)"
Write-Host "[...] 正在下载并安装 OpenClaw, 请稍候..." -ForegroundColor Yellow

try {
    # 优先尝试国内安装源
    Invoke-WebRequest -useb https://clawd.org.cn/install.ps1 | Invoke-Expression
    Write-Host "[OK] OpenClaw 安装完成 (国内源)" -ForegroundColor Green
} catch {
    Write-Host "[!] 国内源失败, 尝试国际源..." -ForegroundColor Yellow
    try {
        Invoke-WebRequest -useb https://openclaw.ai/install.ps1 | Invoke-Expression
        Write-Host "[OK] OpenClaw 安装完成 (国际源)" -ForegroundColor Green
    } catch {
        Write-Host "[!] 在线安装失败, 尝试 npm 全局安装..." -ForegroundColor Yellow
        npm install -g openclaw@latest
        Write-Host "[OK] OpenClaw 通过 npm 安装完成" -ForegroundColor Green
    }
}

# ----------------------------------------------------------
# 5. Windows Defender 排除 (防误报)
# ----------------------------------------------------------
Write-Step "步骤 5/6: 配置 Windows Defender 排除"
$clawDir = "$env:USERPROFILE\.openclaw"
try {
    Add-MpPreference -ExclusionPath $clawDir -ErrorAction SilentlyContinue
    Write-Host "[OK] 已将 $clawDir 添加到 Defender 排除列表" -ForegroundColor Green
} catch {
    Write-Host "[!] 无法自动设置 Defender 排除, 请手动添加: $clawDir" -ForegroundColor Yellow
}

# ----------------------------------------------------------
# 6. 验证安装
# ----------------------------------------------------------
Write-Step "步骤 6/6: 验证安装"
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

try {
    $ver = openclaw --version 2>&1
    Write-Host "[OK] OpenClaw 版本: $ver" -ForegroundColor Green
} catch {
    try {
        $ver = openclaw-cn --version 2>&1
        Write-Host "[OK] OpenClaw (CN) 版本: $ver" -ForegroundColor Green
    } catch {
        Write-Host "[!] 无法验证版本, 可能需要重启终端" -ForegroundColor Yellow
    }
}

# ----------------------------------------------------------
# 完成
# ----------------------------------------------------------
Write-Host "`n" -NoNewline
Write-Host "============================================" -ForegroundColor Green
Write-Host "       OpenClaw (龙虾AI) 安装完成!         " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "下一步操作:" -ForegroundColor Cyan
Write-Host "  1. 打开新的 PowerShell 窗口"
Write-Host "  2. 运行: openclaw onboard --flow quickstart"
Write-Host "  3. 按提示选择AI模型并输入API Key"
Write-Host "  4. 浏览器访问: http://127.0.0.1:18789"
Write-Host ""
Write-Host "详细说明请查看同目录下的 [安装说明书.txt]" -ForegroundColor Yellow
Write-Host ""

Read-Host "按回车键退出"
