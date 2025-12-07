# pgvector_gpu

pgvector Python客户端，支持GPU加速和vector_batch功能。

## 快速安装

```bash
# 克隆仓库
git clone <repository-url>
cd pgvector_gpu-python

# 运行安装脚本（自动检测conda环境）
./install.sh
```

或者直接使用pip：

```bash
pip install -e .
```

## 特性

- ✅ 完整的pgvector Python客户端功能
- ✅ **支持vector_batch类型**：批量向量操作
- ✅ GPU加速支持（需要PostgreSQL扩展支持CUDA编译）
- ✅ 支持多种Python数据库适配器（psycopg3, psycopg2, asyncpg, Django, SQLAlchemy, Peewee）

## 使用示例

```python
from pgvector_gpu import Vector, VectorBatch
from pgvector_gpu.psycopg import register_vector
import psycopg
import numpy as np

# 连接数据库
conn = psycopg.connect("dbname=test user=postgres")
register_vector(conn)

# 单个向量
vec = Vector([1.0, 2.0, 3.0])

# 批量向量（vector_batch）
batch = VectorBatch([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])

# 使用numpy数组自动转换
arr_1d = np.array([1.0, 2.0, 3.0])  # 自动转换为vector
arr_2d = np.array([[1.0, 2.0], [3.0, 4.0]])  # 自动转换为vector_batch
```

## 要求

- Python 3.7+
- numpy >= 1.20.0
- PostgreSQL 13+（需要安装pgvector扩展，支持vector_batch类型）

## 许可证

PostgreSQL License

