#!/bin/bash

# MTran Client 启动脚本

echo "启动 MTran Client..."

# 检查是否安装了 uv
if ! command -v uv &> /dev/null; then
    echo "错误: 未找到 uv。请先安装 uv:"
    echo "curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# 激活虚拟环境（如果存在）
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "创建虚拟环境..."
    uv venv
    source .venv/bin/activate
    echo "安装依赖..."
    uv pip install requests
fi

# 加载环境变量（如果存在 .env 文件）
if [ -f ".env" ]; then
    echo "加载环境变量配置..."
    export $(grep -v '^#' .env | xargs)
fi

# 运行应用
echo "启动应用..."
uv run python -m mtran_client.main
