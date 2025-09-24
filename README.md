# MTran Client

一个基于 Tkinter 的离线翻译客户端，支持连接到 MTranServer 进行英译中翻译。

## 架构设计

项目采用 GUI 和执行逻辑解耦的设计：

- **GUI层** (`main.py`): 提供用户界面，通过调用 CLI 工具执行翻译
- **CLI层** (`cli.py`): 命令行翻译工具，封装翻译逻辑，可独立使用
- **API层** (`api_client.py`): MTranServer API 客户端
- **数据层** (`database.py`): SQLite 数据库管理翻译历史

这种设计的好处：
- 翻译逻辑与界面逻辑分离，提高代码可维护性
- CLI 工具可独立测试和使用
- 支持多种界面（GUI、命令行、Web等）复用同一翻译逻辑

## 功能特性

- 🖥️ 简洁的图形界面，左边原文右边译文
- 🌐 连接 MTranServer 进行离线翻译
- 💾 SQLite 数据库保存翻译历史
- 📋 一键复制翻译结果
- 🔍 搜索和查看历史记录
- ⚙️ 可配置服务器地址和认证

## 安装

### 使用 uv (推荐)

```bash
# 安装 uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 安装项目依赖
uv pip install -e .
```

### 或者使用 pip

```bash
pip install -e .
```

## 使用方法

### 启动 MTranServer

首先确保你已经启动了 MTranServer：

```bash
# 克隆并启动 MTranServer
git clone https://github.com/xxnuo/MTranServer.git
cd MTranServer
python main.py
```

### 启动客户端

```bash
# 运行客户端
mtran-client

# 或者直接运行
python -m mtran_client.main
```

## 界面说明

- **原文区域**: 输入要翻译的英文文本
- **译文区域**: 显示翻译后的中文结果
- **语言选择**: 目前支持英语到中文的翻译
- **控制按钮**:
  - 翻译: 开始翻译
  - 清空: 清除所有文本
  - 复制译文: 复制翻译结果到剪贴板
  - 交换语言: 交换源语言和目标语言
- **历史记录**: 查看和管理翻译历史

## 快捷键

- `Ctrl+Enter` 或 `Ctrl+T`: 翻译
- `Ctrl+L`: 清空文本

## 配置

### 方法1: 通过界面设置

点击"设置"按钮可以配置：

- 服务器地址: MTranServer 的 URL
- API Token: 如果服务器需要认证

### 方法2: 环境变量配置

创建 `.env` 文件（复制 `env-example.txt`）：

```bash
cp env-example.txt .env
```

编辑 `.env` 文件：

```bash
# MTranServer 服务器地址
MTRAN_SERVER_URL=http://192.168.147.49:8989

# API Token (如果服务器需要认证)
MTRAN_API_TOKEN=your_api_token_here
```

然后使用启动脚本启动应用：

```bash
./start.sh
```

或者使用Token设置助手：

```bash
./setup_server_token.sh
```

### 命令行工具

项目还提供了独立的命令行翻译工具：

```bash
# 基本翻译
mtran-cli "Hello world"

# 指定语言
mtran-cli "Bonjour le monde" --source fr --target zh

# 指定服务器和认证
mtran-cli "Hello" --server http://localhost:5000 --token your_token

# 不保存历史记录
mtran-cli "Test" --no-history

# JSON格式输出（用于编程调用）
mtran-cli "Hello" --format json
```

CLI 工具返回 JSON 格式的结果，包含翻译结果、错误信息等，便于其他程序调用。

如果 MTranServer 需要认证但你没有 API token，可以：

1. **检查 MTranServer 的配置**：查看是否可以关闭认证
2. **在 MTranServer 中设置环境变量**：
   ```bash
   export API_TOKEN=your_token_here
   # 或
   export CORE_API_TOKEN=your_token_here
   ```
3. **在客户端设置相同的 token**：
   - 通过界面设置：点击"设置"按钮，输入API Token
   - 通过环境变量：在 `.env` 文件中设置 `MTRAN_API_TOKEN=your_token_here`
4. **重启服务器**：设置token后需要重启MTranServer

## 数据库

翻译历史保存在 `translation_history.db` 文件中，包含：

- 原文和译文
- 语言方向
- 时间戳
- 服务器信息

## 依赖

- tkinter (通常随 Python 安装)
- requests
- sqlite3 (通常随 Python 安装)

## 开发

项目结构：

```
mtran_client/
├── __init__.py
├── main.py          # 主界面（调用CLI工具）
├── cli.py           # 命令行翻译工具
├── config.py        # 配置
├── api_client.py    # API 客户端
├── database.py      # 数据库管理
└── history_window.py # 历史记录窗口
```

## 许可证

MIT License
