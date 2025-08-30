#!/usr/bin/env python3
"""
Setup script for AI Surveillance System
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

# Read development requirements
def read_dev_requirements():
    try:
        with open("requirements-dev.txt", "r", encoding="utf-8") as fh:
            return [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    except FileNotFoundError:
        return []

setup(
    name="ai-surveillance-system",
    version="1.0.0",
    author="AI Surveillance System Team",
    author_email="your.email@example.com",
    description="A comprehensive AI-powered surveillance system for real-time anomaly detection",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-surveillance-system",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/ai-surveillance-system/issues",
        "Documentation": "https://github.com/yourusername/ai-surveillance-system/wiki",
        "Source Code": "https://github.com/yourusername/ai-surveillance-system",
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Intended Audience :: Information Technology",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Image Processing",
        "Topic :: Scientific/Engineering :: Computer Vision",
        "Topic :: Security",
        "Topic :: Multimedia :: Video",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Monitoring",
        "Topic :: System :: Networking :: Monitoring",
    ],
    keywords="ai, surveillance, computer-vision, object-detection, anomaly-detection, security, monitoring, yolo, opencv, flask",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": read_dev_requirements(),
        "test": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
        ],
        "docs": [
            "sphinx>=6.0.0",
            "sphinx-rtd-theme>=1.2.0",
            "myst-parser>=1.0.0",
        ],
        "gpu": [
            "torch>=1.13.1+cu117",  # CUDA 11.7 version
            "torchvision>=0.14.1+cu117",
        ],
    },
    entry_points={
        "console_scripts": [
            "ai-surveillance=run:main",
            "surveillance-system=run:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.yml", "*.json", "*.html", "*.css", "*.js"],
    },
    exclude_package_data={
        "": ["*.pyc", "*.pyo", "__pycache__", "*.pt", "*.pth", "*.avi", "*.mp4"],
    },
    zip_safe=False,
    platforms=["any"],
    license="MIT",
    license_files=["LICENSE"],
    maintainer="AI Surveillance System Team",
    maintainer_email="your.email@example.com",
    download_url="https://github.com/yourusername/ai-surveillance-system/archive/v1.0.0.tar.gz",
    provides=["ai_surveillance_system"],
    requires_python=">=3.8",
    setup_requires=[
        "setuptools>=45",
        "wheel",
    ],
    test_suite="tests",
    tests_require=[
        "pytest>=7.0.0",
        "pytest-cov>=4.0.0",
    ],
)
