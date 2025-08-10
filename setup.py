#!/usr/bin/env python3
"""
Setup script for Pool 61 Scorekeeper - Standalone Desktop Application
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, "r", encoding="utf-8") as f:
            return f.read()
    return "Pool 61 Scorekeeper - Standalone Desktop Application"

setup(
    name="pool61-scorekeeper",
    version="1.0.0",
    description="A beautiful standalone desktop application for tracking Pool 61 games",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    author="CerDoopsS",
    author_email="joshuaclet2@gmail.com",
    url="https://github.com/pool61/pool61-scorekeeper",
    packages=find_packages(),
    py_modules=["pool61_app"],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Games/Entertainment",
        "Topic :: Desktop Environment",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Operating System :: OS Independent",
    ],
    keywords=["pool", "game", "scorekeeper", "desktop", "tkinter", "gui"],
    python_requires=">=3.8",
    install_requires=[
        # No external dependencies - uses only Python standard library
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "pool61=pool61_app:main",
            "pool61-scorekeeper=pool61_app:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    platforms=["any"],
)
