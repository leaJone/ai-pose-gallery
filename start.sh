#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PORT="${PORT:-5173}"
if ! [[ "$PORT" =~ ^[0-9]+$ ]]; then
  echo "无效端口: $PORT" >&2
  exit 1
fi

# 若默认端口已被占用，自动顺延寻找空闲端口
while lsof -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; do
  echo "端口 $PORT 已被占用，尝试 $((PORT + 1))..."
  PORT=$((PORT + 1))
done

if [ ! -d "node_modules" ]; then
  echo "首次运行，正在安装依赖..."
  npm install
fi

echo "正在启动本地 AI 角色参考与合成工作台..."
echo "  首页:   http://127.0.0.1:${PORT}/"
echo "  合成台: http://127.0.0.1:${PORT}/studio"
echo "  MCP:    http://127.0.0.1:${PORT}/mcp"
exec npm run dev -- --host 127.0.0.1 --port "$PORT"
