#!/usr/bin/env python
import sys

if sys.version_info < (3, 7):
    sys.exit("Python >= 3.7 required")

from setuptools import setup

long_description = """
A Python package for searching tweets using Twitter/X's internal API.
Useful for finding tweets that are not available through the official API,
including older tweets and advanced search queries.
""".strip()

setup(
    name="twitterwebsearch",
    version="0.3.0",
    author="Raynor Vliegendhart",
    author_email="ShinNoNoir@gmail.com",
    url="https://github.com/ShinNoNoir/twitterwebsearch",
    packages=["twitterwebsearch"],
    description="Package for Twitter/X web search",
    long_description=long_description,
    platforms="Any",
    license="MIT (see: LICENSE.txt)",
    keywords="Twitter, X, search, tweets",
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.25.0",
    ],
)