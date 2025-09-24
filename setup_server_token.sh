#!/bin/bash

# MTranServer Token 设置脚本

echo "MTranServer Token 设置助手"
echo "=========================="

# 检查MTranServer是否运行
if curl -s http://192.168.147.49:8989/version > /dev/null 2>&1; then
    echo "✓ MTranServer 正在运行"
else
    echo "✗ MTranServer 未运行，请先启动 MTranServer"
    echo "  示例: python main.py"
    exit 1
fi

echo ""
echo "设置步骤："
echo "1. 在 MTranServer 目录中运行以下命令："
echo "   export API_TOKEN=your_secret_token"
echo "   # 或者"
echo "   export CORE_API_TOKEN=your_secret_token"
echo ""
echo "2. 重启 MTranServer"
echo ""
echo "3. 在客户端设置相同的 token："
echo "   - 通过界面：点击设置按钮输入token"
echo "   - 或创建 .env 文件："
echo "     echo 'MTRAN_API_TOKEN=your_secret_token' > .env"
echo ""
echo "4. 重启客户端："
echo "   ./start.sh"

echo ""
echo "测试翻译功能："
echo "curl -H 'Authorization: Bearer your_secret_token' -X POST http://192.168.147.49:8989/translate -H 'Content-Type: application/json' -d '{\"text\": \"Hello\", \"source\": \"en\", \"target\": \"zh\"}'"
