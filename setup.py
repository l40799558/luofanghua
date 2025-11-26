"""
Setup script for mhxy-bot package.

For modern installation, prefer using pyproject.toml with:
    pip install -e .
"""

from setuptools import setup, find_packages

setup(
    name="mhxy-bot",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "PyAutoGUI>=0.9.54",
        "Pillow>=10.1.0",
        "opencv-python>=4.8.1.78",
        "python-dotenv>=1.0.0",
        "numpy>=1.26.2",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
            "black>=23.12.0",
            "ruff>=0.1.8",
            "mypy>=1.7.1",
        ],
    },
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "mhxy-bot=mhxy_bot.__main__:main",
        ],
    },
)
