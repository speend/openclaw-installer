#!/bin/bash
# ============================================================
#  OpenClaw (龙虾AI) macOS 一键安装脚本
#  适用系统: macOS 12 Monterey 及以上
#  运行方式: 打开终端 -> bash install_openclaw_mac.sh
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

step() {
    echo ""
    echo -e "${CYAN}========================================${NC}"
    echo -e "${YELLOW}  $1${NC}"
    echo -e "${CYAN}========================================${NC}"
    echo ""
}

ok() {
    echo -e "${GREEN}[OK] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[!] $1${NC}"
}

fail() {
    echo -e "${RED}[ERROR] $1${NC}"
}

command_exists() {
    command -v "$1" &> /dev/null
}

# ----------------------------------------------------------
# 0. 检查 macOS 版本和芯片
# ----------------------------------------------------------
step "步骤 0/6: 检查系统环境"
OS_VER=$(sw_vers -productVersion 2>/dev/null || echo "unknown")
echo "macOS 版本: $OS_VER"
ARCH=$(uname -m)
echo "芯片架构: $ARCH"
MAC_MODEL=$(sysctl -n hw.model 2>/dev/null || echo "unknown")
echo "Mac 型号: $MAC_MODEL"

if [[ "$ARCH" == "arm64" ]]; then
    ok "检测到 Apple Silicon (M 系列芯片)"
elif [[ "$ARCH" == "x86_64" ]]; then
    ok "检测到 Intel 芯片"
    echo ""
    echo -e "${CYAN}--- Intel Mac 兼容模式 ---${NC}"
    echo "老款 Intel Mac 完全支持, 无需担心。"
    echo "Homebrew 将安装到 /usr/local (Intel 标准路径)"
else
    warn "未知架构: $ARCH"
fi

# 检查 macOS 版本是否满足最低要求 (10.15 Catalina)
MAJOR_VER=$(echo "$OS_VER" | cut -d. -f1)
MINOR_VER=$(echo "$OS_VER" | cut -d. -f2)
if [[ "$MAJOR_VER" -lt 10 ]] || { [[ "$MAJOR_VER" -eq 10 ]] && [[ "$MINOR_VER" -lt 15 ]]; }; then
    echo ""
    fail "你的 macOS 版本 ($OS_VER) 低于最低要求 (10.15 Catalina)"
    echo ""
    echo "可选方案:"
    echo "  1. 升级 macOS: 苹果图标 -> 系统偏好设置 -> 软件更新"
    echo "  2. 如果无法升级, 尝试使用旧版兼容安装 (Node.js 18):"
    echo "     brew install node@18"
    echo "     npm install -g openclaw@legacy"
    echo ""
    read -p "是否继续尝试安装? (y/N): " CONTINUE
    if [[ "$CONTINUE" != "y" && "$CONTINUE" != "Y" ]]; then
        echo "安装已取消。"
        exit 0
    fi
    USE_LEGACY=true
else
    ok "macOS 版本满足要求"
    USE_LEGACY=false
fi

# ----------------------------------------------------------
# 1. 检查并安装 Homebrew
# ----------------------------------------------------------
step "步骤 1/6: 检查 Homebrew"
if command_exists brew; then
    ok "Homebrew 已安装: $(brew --version | head -1)"
else
    echo "正在安装 Homebrew (macOS 包管理器)..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

    # Apple Silicon 需要额外配置 PATH
    if [[ "$ARCH" == "arm64" ]]; then
        echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
        eval "$(/opt/homebrew/bin/brew shellenv)"
    fi
    ok "Homebrew 安装完成"
fi

# ----------------------------------------------------------
# 2. 检查并安装 Git
# ----------------------------------------------------------
step "步骤 2/6: 检查 Git"
if command_exists git; then
    ok "Git 已安装: $(git --version)"
else
    echo "正在安装 Git..."
    brew install git
    ok "Git 安装完成"
fi

# ----------------------------------------------------------
# 3. 检查并安装 Node.js v22
# ----------------------------------------------------------
step "步骤 3/6: 检查 Node.js"

# 根据系统版本决定安装 Node 22 还是 Node 18
if [ "$USE_LEGACY" = true ]; then
    TARGET_NODE="18"
    echo -e "${YELLOW}老版本 macOS, 将安装 Node.js v18 LTS (兼容模式)${NC}"
else
    TARGET_NODE="22"
fi

NODE_OK=false
if command_exists node; then
    NODE_VER=$(node --version)
    if [[ "$NODE_VER" == v${TARGET_NODE}.* ]]; then
        ok "Node.js 已安装: $NODE_VER"
        NODE_OK=true
    else
        warn "检测到 Node.js $NODE_VER, 需要 v${TARGET_NODE} LTS"
    fi
fi

if [ "$NODE_OK" = false ]; then
    echo "正在安装 Node.js v${TARGET_NODE} LTS..."
    brew install node@${TARGET_NODE}
    brew link node@${TARGET_NODE} --force --overwrite 2>/dev/null || true
    ok "Node.js v${TARGET_NODE} 安装完成"
fi

# ----------------------------------------------------------
# 4. 设置 npm 镜像 (国内加速)
# ----------------------------------------------------------
step "步骤 4/6: 配置 npm 国内镜像"
npm config set registry https://registry.npmmirror.com
ok "npm 镜像已设置为 npmmirror (国内加速)"

# ----------------------------------------------------------
# 5. 安装 OpenClaw
# ----------------------------------------------------------
step "步骤 5/6: 安装 OpenClaw (龙虾AI)"
echo "正在下载并安装 OpenClaw, 请稍候..."

INSTALL_OK=false

# 尝试方法1: 国内安装源
if [ "$INSTALL_OK" = false ]; then
    echo "尝试国内安装源..."
    if curl -fsSL https://clawd.org.cn/install.sh | bash 2>/dev/null; then
        ok "OpenClaw 安装完成 (国内源)"
        INSTALL_OK=true
    else
        warn "国内源失败, 尝试其他方式..."
    fi
fi

# 尝试方法2: 国际安装源
if [ "$INSTALL_OK" = false ]; then
    echo "尝试国际安装源..."
    if curl -fsSL https://openclaw.ai/install.sh | bash 2>/dev/null; then
        ok "OpenClaw 安装完成 (国际源)"
        INSTALL_OK=true
    else
        warn "国际源失败, 尝试 npm 安装..."
    fi
fi

# 尝试方法3: npm 全局安装
if [ "$INSTALL_OK" = false ]; then
    echo "尝试 npm 全局安装..."
    if [ "$USE_LEGACY" = true ]; then
        echo -e "${YELLOW}老版本 macOS, 安装 OpenClaw 兼容版...${NC}"
        npm install -g openclaw@legacy
    else
        npm install -g openclaw@latest
    fi
    ok "OpenClaw 通过 npm 安装完成"
    INSTALL_OK=true
fi

# ----------------------------------------------------------
# 6. 验证安装
# ----------------------------------------------------------
step "步骤 6/6: 验证安装"

# 刷新 PATH
export PATH="/usr/local/bin:/opt/homebrew/bin:$HOME/.npm-global/bin:$(npm config get prefix)/bin:$PATH"

if command_exists openclaw; then
    VER=$(openclaw --version 2>&1)
    ok "OpenClaw 版本: $VER"
elif command_exists openclaw-cn; then
    VER=$(openclaw-cn --version 2>&1)
    ok "OpenClaw (CN) 版本: $VER"
else
    warn "无法验证版本, 请关闭终端重新打开后输入: openclaw --version"
fi

# ----------------------------------------------------------
# 完成
# ----------------------------------------------------------
echo ""
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}       OpenClaw (龙虾AI) 安装完成!         ${NC}"
echo -e "${GREEN}============================================${NC}"
echo ""
echo -e "${CYAN}下一步操作:${NC}"
echo "  1. 关闭并重新打开终端"
echo "  2. 运行: openclaw onboard --flow quickstart"
echo "  3. 按提示选择AI模型并输入 API Key"
echo "  4. 浏览器访问: http://127.0.0.1:18789"
echo ""
echo -e "${YELLOW}详细说明请查看同目录下的 [Mac安装说明书.txt]${NC}"
echo ""
