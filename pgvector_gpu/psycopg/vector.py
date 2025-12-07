import psycopg
from psycopg.adapt import Loader, Dumper
from psycopg.pq import Format
from .. import Vector, VectorBatch


class VectorDumper(Dumper):

    format = Format.TEXT

    def dump(self, obj):
        return Vector._to_db(obj).encode('utf8')


class VectorBinaryDumper(VectorDumper):

    format = Format.BINARY

    def dump(self, obj):
        return Vector._to_db_binary(obj)


class VectorLoader(Loader):

    format = Format.TEXT

    def load(self, data):
        if isinstance(data, memoryview):
            data = bytes(data)
        return Vector._from_db(data.decode('utf8'))


class VectorBinaryLoader(VectorLoader):

    format = Format.BINARY

    def load(self, data):
        if isinstance(data, memoryview):
            data = bytes(data)
        return Vector._from_db_binary(data)


class VectorBatchDumper(Dumper):

    format = Format.TEXT

    def dump(self, obj):
        return VectorBatch._to_db(obj).encode('utf8')


class VectorBatchBinaryDumper(VectorBatchDumper):

    format = Format.BINARY

    def dump(self, obj):
        return VectorBatch._to_db_binary(obj)


class VectorBatchLoader(Loader):

    format = Format.TEXT

    def load(self, data):
        if isinstance(data, memoryview):
            data = bytes(data)
        return VectorBatch._from_db(data.decode('utf8'))


class VectorBatchBinaryLoader(VectorBatchLoader):

    format = Format.BINARY

    def load(self, data):
        if isinstance(data, memoryview):
            data = bytes(data)
        return VectorBatch._from_db_binary(data)


def register_vector_info(context, info):
    if info is None:
        raise psycopg.ProgrammingError('vector type not found in the database')
    info.register(context)

    # add oid to anonymous class for set_types
    text_dumper = type('', (VectorDumper,), {'oid': info.oid})
    binary_dumper = type('', (VectorBinaryDumper,), {'oid': info.oid})

    adapters = context.adapters
    adapters.register_dumper(Vector, text_dumper)
    adapters.register_dumper(Vector, binary_dumper)
    adapters.register_loader(info.oid, VectorLoader)
    adapters.register_loader(info.oid, VectorBinaryLoader)


def register_vector_batch_info(context, info):
    if info is None:
        raise psycopg.ProgrammingError('vector_batch type not found in the database')
    info.register(context)

    # add oid to anonymous class for set_types
    text_dumper = type('', (VectorBatchDumper,), {'oid': info.oid})
    binary_dumper = type('', (VectorBatchBinaryDumper,), {'oid': info.oid})

    adapters = context.adapters
    adapters.register_dumper(VectorBatch, text_dumper)
    adapters.register_dumper(VectorBatch, binary_dumper)
    adapters.register_loader(info.oid, VectorBatchLoader)
    adapters.register_loader(info.oid, VectorBatchBinaryLoader)


def register_ndarray_dumper(context, vector_info, vector_batch_info=None):
    """注册numpy.ndarray的智能dumper，根据维度选择vector或vector_batch"""
    import numpy as np
    from psycopg.adapt import PyFormat
    adapters = context.adapters
    
    # 获取已注册的 Vector 和 VectorBatch dumpers
    vector_text_dumper = adapters.get_dumper(Vector, PyFormat.TEXT)
    vector_binary_dumper = adapters.get_dumper(Vector, PyFormat.BINARY)
    
    vectorbatch_text_dumper = None
    vectorbatch_binary_dumper = None
    if vector_batch_info is not None:
        vectorbatch_text_dumper = adapters.get_dumper(VectorBatch, PyFormat.TEXT)
        vectorbatch_binary_dumper = adapters.get_dumper(VectorBatch, PyFormat.BINARY)
    
    class NDArrayTextDumper(Dumper):
        format = Format.TEXT
        
        def __init__(self, cls, context=None):
            super().__init__(cls, context)
            self._obj_to_dump = None
        
        def dump(self, obj):
            if not isinstance(obj, np.ndarray):
                raise TypeError(f"expected numpy.ndarray, got {type(obj)}")
            
            if obj.ndim == 1:
                # 一维数组转换为vector
                return Vector._to_db(obj).encode('utf8')
            elif obj.ndim == 2 and vector_batch_info is not None:
                # 二维数组转换为vector_batch
                return VectorBatch._to_db(obj).encode('utf8')
            elif obj.ndim == 2:
                raise ValueError(f"vector_batch type not available, cannot handle 2D arrays")
            else:
                raise ValueError(f"numpy.ndarray must be 1D or 2D, got {obj.ndim}D")
        
        def quote(self, obj):
            # 根据维度选择正确的 dumper 和 oid
            if not isinstance(obj, np.ndarray):
                raise TypeError(f"expected numpy.ndarray, got {type(obj)}")
            
            if obj.ndim == 1:
                # 使用 vector dumper
                self.oid = vector_info.oid
                return super().quote(obj)
            elif obj.ndim == 2 and vector_batch_info is not None:
                # 使用 vector_batch dumper  
                self.oid = vector_batch_info.oid
                return super().quote(obj)
            elif obj.ndim == 2:
                raise ValueError(f"vector_batch type not available, cannot handle 2D arrays")
            else:
                raise ValueError(f"numpy.ndarray must be 1D or 2D, got {obj.ndim}D")
    
    class NDArrayBinaryDumper(Dumper):
        format = Format.BINARY
        
        def __init__(self, cls, context=None):
            super().__init__(cls, context)
            # 不设置默认 oid，让 get_oid 动态决定
        
        def dump(self, obj):
            if not isinstance(obj, np.ndarray):
                raise TypeError(f"expected numpy.ndarray, got {type(obj)}")
            
            # 根据维度设置正确的 oid
            if obj.ndim == 1:
                # 一维数组转换为vector
                self.oid = vector_info.oid
                return Vector._to_db_binary(obj)
            elif obj.ndim == 2:
                if vector_batch_info is None:
                    raise ValueError(
                        "vector_batch type not available in database. "
                        "Please ensure the vector extension is properly installed and vector_batch type exists."
                    )
                # 二维数组转换为vector_batch
                # 确保 oid 正确设置，这样 psycopg 才能正确识别类型
                self.oid = vector_batch_info.oid
                return VectorBatch._to_db_binary(obj)
            else:
                raise ValueError(f"numpy.ndarray must be 1D or 2D, got {obj.ndim}D")
        
        def get_oid(self, obj):
            # 动态返回正确的 oid
            # 这个方法在 psycopg 准备参数时会被调用
            if isinstance(obj, np.ndarray):
                if obj.ndim == 1:
                    return vector_info.oid
                elif obj.ndim == 2:
                    if vector_batch_info is None:
                        # 如果 vector_batch 类型不存在，抛出错误而不是返回 0
                        raise ValueError(
                            "vector_batch type not available in database. "
                            "Please ensure the vector extension is properly installed and vector_batch type exists. "
                            f"Attempted to convert 2D array with shape {obj.shape} to vector_batch."
                        )
                    # 确保返回正确的 oid
                    oid = vector_batch_info.oid
                    if oid == 0 or oid is None:
                        raise ValueError(
                            f"vector_batch_info.oid is invalid: {oid}. "
                            "Please ensure the vector extension is properly installed."
                        )
                    return oid
            return 0
    
    # 注册 dumpers
    adapters.register_dumper(np.ndarray, NDArrayTextDumper)
    adapters.register_dumper(np.ndarray, NDArrayBinaryDumper)
