#!/usr/bin/env python
import os
import sys

# Upgraded sanity gatecheck to enforce modern Python 3 environments
if sys.version_info < (3, 7):
    print("Python >= 3.7 required for modern Tweepy integration.")
    sys.exit(1)

from setuptools import setup

long_description = '''
A modern Python 3 package wrapper utilizing Tweepy to safely search, 
stream, and archive historical Tweet metrics using the official X API v2.
'''.strip()

# Safely load requirements.txt using modern Python context managers with UTF-8
requirements_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
if os.path.exists(requirements_path):
    with open(requirements_path, 'r', encoding='utf-8') as f:
        install_requires = [line.strip() for line in f if line.strip() and not line.startswith('#')]
else:
    # Fallback to standard dependency arrays if requirements file is missing
    install_requires = ['tweepy>=4.14.0']

setup(
    name='twitterwebsearch',
    version='1.0.0',  # Incremented major version reflecting complete API refactor
    author='Raynor Vliegendhart',
    author_email='ShinNoNoir@gmail.com',
    url='https://github.com/ShinNoNoir/twitterwebsearch',

    packages=['twitterwebsearch'],
    python_requires='>=3.7',  # Formally specifies installation environment limits

    description="Refactored Python 3 X (Twitter) API search wrapper using Tweepy",
    long_description=long_description,
    platforms='Any',
    license='MIT (see: LICENSE.txt)',
    keywords='Twitter, X, API, search, tweepy',

    install_requires=install_requires,
)