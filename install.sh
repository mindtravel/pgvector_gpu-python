#!/bin/bash
# pgvector_gpu 快速安装脚本
# 用法: ./install.sh 或 bash install.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "正在安装 pgvector_gpu..."

# 检查是否在conda环境中
if [ -z "$CONDA_DEFAULT_ENV" ]; then
    echo "警告: 未检测到conda环境，将安装到当前Python环境"
else
    echo "检测到conda环境: $CONDA_DEFAULT_ENV"
fi

# 安装包
pip install -e . --quiet

echo "✓ pgvector_gpu 安装成功！"
echo ""
echo "验证安装:"
python -c "from pgvector_gpu import Vector, VectorBatch; print('✓ VectorBatch 可用')" 2>/dev/null || echo "⚠ 导入测试失败，请检查Python环境"

