#!/usr/bin/env python
"""Setup script for shopify-bridge package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="shopify-bridge",
    version="0.1.0",
    author="Your Name",
    author_email="you@example.com",
    description="Flask bridge for Shopify order voucher redemption with GraphQL API integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/shopify-bridge",
    license="MIT",
    packages=find_packages(exclude=["tests", "*.tests", "*.tests.*"]),
    python_requires=">=3.10",
    install_requires=[
        "Flask>=2.3",
        "Flask-WTF>=1.2",
        "requests>=2.31",
        "python-dotenv>=1.0",
        "redis>=4.5",
        "tenacity>=8.2",
        "gunicorn>=21.1",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4",
            "pytest-cov>=4.1",
            "requests-mock>=1.11",
            "fakeredis>=2.0",
            "black>=23.0",
            "flake8>=6.0",
            "pylint>=2.17",
        ],
    },
    entry_points={
        "console_scripts": [
            "shopify-bridge=app:app.run",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Framework :: Flask",
        "Topic :: Internet :: WWW/HTTP",
    ],
    include_package_data=True,
    zip_safe=False,
)
