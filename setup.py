from setuptools import setup, find_packages

setup(
    name="e-learnx",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "cassandra-driver>=3.28.0",
        "redis>=5.0.1",
        "fastapi>=0.104.1",
        "uvicorn[standard]>=0.24.0",
        "pydantic>=2.5.0",
        "python-dotenv>=1.0.0",
        "faker>=20.1.0"
    ],
    python_requires=">=3.9",
    author="Votre Nom",
    description="Plateforme E-Learning distribuée avec Cassandra et Redis",
    keywords="cassandra redis e-learning fastapi",
)