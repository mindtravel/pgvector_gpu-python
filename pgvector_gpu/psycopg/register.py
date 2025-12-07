from psycopg.types import TypeInfo
from .bit import register_bit_info
from .halfvec import register_halfvec_info
from .sparsevec import register_sparsevec_info
from .vector import register_vector_info, register_vector_batch_info, register_ndarray_dumper


def register_vector(context):
    info = TypeInfo.fetch(context, 'vector')
    register_vector_info(context, info)

    vector_batch_info = TypeInfo.fetch(context, 'vector_batch')
    if vector_batch_info is not None:
        register_vector_batch_info(context, vector_batch_info)
    else:
        # 如果 vector_batch 类型不存在，打印警告
        import warnings
        warnings.warn(
            "vector_batch type not found in database. "
            "2D numpy arrays will not be automatically converted to vector_batch. "
            "Please ensure the vector extension is properly installed with vector_batch support.",
            UserWarning
        )
    
    # 总是注册 ndarray dumper（即使没有 vector_batch 类型）
    register_ndarray_dumper(context, info, vector_batch_info)

    info = TypeInfo.fetch(context, 'bit')
    register_bit_info(context, info)

    info = TypeInfo.fetch(context, 'halfvec')
    if info is not None:
        register_halfvec_info(context, info)

    info = TypeInfo.fetch(context, 'sparsevec')
    if info is not None:
        register_sparsevec_info(context, info)


async def register_vector_async(context):
    info = await TypeInfo.fetch(context, 'vector')
    register_vector_info(context, info)

    vector_batch_info = await TypeInfo.fetch(context, 'vector_batch')
    if vector_batch_info is not None:
        register_vector_batch_info(context, vector_batch_info)
    
    # 总是注册 ndarray dumper（即使没有 vector_batch 类型）
    register_ndarray_dumper(context, info, vector_batch_info)

    info = await TypeInfo.fetch(context, 'bit')
    register_bit_info(context, info)

    info = await TypeInfo.fetch(context, 'halfvec')
    if info is not None:
        register_halfvec_info(context, info)

    info = await TypeInfo.fetch(context, 'sparsevec')
    if info is not None:
        register_sparsevec_info(context, info)
