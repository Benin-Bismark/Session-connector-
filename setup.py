from setuptools import find_packages, setup

setup(
    name="session-connector",
    version="1.0.0",
    description="Cross-session memory persistence for AI agents",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Benin-Bismark",
    author_email="",
    url="https://github.com/Benin-Bismark/Session-connector-.git",
    packages=find_packages(),
    py_modules=["session_connector"],
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": ["pytest>=7.0.0", "black>=23.0.0", "ruff>=0.1.0"],
    },
    entry_points={
        "console_scripts": [
            "session-connector=session_connector:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    keywords="ai agent memory persistence session claude-code",
)
