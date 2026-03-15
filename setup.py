from setuptools import setup, find_packages

setup(
    name="pongplus",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "arcade",
    ],
    entry_points={
        "console_scripts": [
            "pongplus = main:main",
        ],
    },
)
