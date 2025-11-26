"""
Setup script for MHXY Bot with screen control toolkit.
"""

from setuptools import setup, find_packages
import os

# Read the README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

# Read requirements
with open('requirements.txt') as f:
    requirements = f.read().splitlines()

setup(
    name="mhxy-bot",
    version="0.1.0",
    author="MHXY Bot Team",
    description="Automation script for MHXY game tasks with auto-login functionality",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/mhxy-bot",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Games/Entertainment",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Utilities",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
            "black>=23.12.0",
            "ruff>=0.1.8",
            "mypy>=1.7.1",
        ],
    },
    entry_points={
        "console_scripts": [
            "mhxy-bot=mhxy_bot.__main__:main",
        ],
    },
    include_package_data=True,
    package_data={
        "mhxy_bot": ["../templates/**/*.png", "../templates/**/*.md"],
    },
    keywords="automation game bot mhxy auto-login screen-control",
    project_urls={
        "Bug Reports": "https://github.com/your-username/mhxy-bot/issues",
        "Source": "https://github.com/your-username/mhxy-bot",
        "Documentation": "https://github.com/your-username/mhxy-bot/blob/main/README.md",
    },
)