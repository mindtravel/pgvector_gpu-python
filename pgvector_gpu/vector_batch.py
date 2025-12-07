import numpy as np
from struct import pack, unpack_from


class VectorBatch:
    def __init__(self, value):
        # 确保输入是numpy数组
        if not isinstance(value, np.ndarray):
            value = np.asarray(value, dtype='>f4')
        
        # 确保数据类型正确
        if value.dtype != '>f4':
            value = value.astype('>f4')

        if value.ndim != 2:
            raise ValueError('expected ndim to be 2 for vector batch')

        self._value = value

    def __repr__(self):
        return f'VectorBatch({self.to_list()})'

    def __eq__(self, other):
        if isinstance(other, self.__class__):
            return np.array_equal(self.to_numpy(), other.to_numpy())
        return False

    def count(self):
        """返回向量批次中的向量数量"""
        return self._value.shape[0]

    def dimensions(self):
        """返回每个向量的维度"""
        return self._value.shape[1]

    def to_list(self):
        """转换为Python列表"""
        return self._value.tolist()

    def to_numpy(self):
        """转换为numpy数组"""
        return self._value

    def to_text(self):
        """转换为文本格式，用于数据库存储"""
        vectors = []
        for i in range(self.count()):
            vector_str = '[' + ','.join([str(float(v)) for v in self._value[i]]) + ']'
            vectors.append(vector_str)
        return '[' + ','.join(vectors) + ']'

    def to_binary(self):
        """转换为二进制格式，用于数据库存储"""
        count = self.count()
        dim = self.dimensions()
        return pack('>HH', count, dim) + self._value.tobytes()

    @classmethod
    def from_text(cls, value):
        """从文本格式创建VectorBatch"""
        # 解析格式: [[1,2,3],[4,5,6],[7,8,9]]
        if not value.startswith('[') or not value.endswith(']'):
            raise ValueError('invalid vector batch format')
        
        # 移除外层括号
        content = value[1:-1]
        vectors = []
        
        # 简单的解析逻辑，假设格式正确
        i = 0
        while i < len(content):
            if content[i] == '[':
                # 找到匹配的右括号
                j = i + 1
                bracket_count = 1
                while j < len(content) and bracket_count > 0:
                    if content[j] == '[':
                        bracket_count += 1
                    elif content[j] == ']':
                        bracket_count -= 1
                    j += 1
                
                # 提取向量字符串
                vector_str = content[i:j]
                vector_values = [float(v.strip()) for v in vector_str[1:-1].split(',')]
                vectors.append(vector_values)
                i = j
            else:
                i += 1
        
        if not vectors:
            raise ValueError('empty vector batch')
        
        return cls(np.array(vectors, dtype='>f4'))

    @classmethod
    def from_binary(cls, value):
        """从二进制格式创建VectorBatch"""
        count, dim = unpack_from('>HH', value)
        return cls(np.frombuffer(value, dtype='>f4', count=count*dim, offset=4).reshape(count, dim))

    @classmethod
    def _to_db(cls, value, dim=None):
        """转换为数据库格式"""
        if value is None:
            return value

        if not isinstance(value, cls):
            value = cls(value)

        if dim is not None and value.dimensions() != dim:
            raise ValueError('expected %d dimensions, not %d' % (dim, value.dimensions()))

        return value.to_text()

    @classmethod
    def _to_db_binary(cls, value):
        """转换为数据库二进制格式"""
        if value is None:
            return value

        if not isinstance(value, cls):
            value = cls(value)

        return value.to_binary()

    @classmethod
    def _from_db(cls, value):
        """从数据库格式创建"""
        if value is None or isinstance(value, np.ndarray):
            return value

        return cls.from_text(value).to_numpy().astype(np.float32)

    @classmethod
    def _from_db_binary(cls, value):
        """从数据库二进制格式创建"""
        if value is None or isinstance(value, np.ndarray):
            return value

        return cls.from_binary(value).to_numpy().astype(np.float32)
