from setuptools import setup, find_packages
import os

# 读取README文件
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return ''

setup(
    name='pgvector-gpu',
    version='0.8.0',
    description='pgvector Python client with GPU acceleration and vector_batch support',
    long_description=read_readme(),
    long_description_content_type='text/markdown',
    author='pgvector-gpu',
    url='https://github.com/pgvector/pgvector',
    packages=['pgvector_gpu'],
    package_dir={'pgvector_gpu': 'pgvector_gpu'},
    python_requires='>=3.7',
    install_requires=[
        'numpy>=1.20.0',
    ],
    extras_require={
        'psycopg': ['psycopg[binary]>=3.0.0'],
        'psycopg2': ['psycopg2-binary>=2.9.0'],
        'asyncpg': ['asyncpg>=0.24.0'],
        'django': ['django>=3.2'],
        'sqlalchemy': ['sqlalchemy>=1.4'],
        'peewee': ['peewee>=3.14'],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: PostgreSQL License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Database',
    ],
)

