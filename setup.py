#!/usr/bin/env python
import sys
from pathlib import Path

if sys.version_info < (3, 9):
    print('Python >= 3.9 required')
    sys.exit(1)

from setuptools import setup

here = Path(__file__).resolve().parent
long_description = (
    (here / 'README.md').read_text(encoding='utf-8')
    if (here / 'README.md').exists() else ''
)
requirements = [
    line.strip()
    for line in (here / 'requirements.txt').read_text(encoding='utf-8').splitlines()
    if line.strip() and not line.strip().startswith('#')
]

setup(
    name='twitterwebsearch',
    version='0.3.0',
    author='Raynor Vliegendhart',
    author_email='ShinNoNoir@gmail.com',
    url='https://github.com/ShinNoNoir/twitterwebsearch',

    packages=['twitterwebsearch'],

    description="Package for Twitter's web search",
    long_description=long_description,
    long_description_content_type='text/markdown',
    platforms='Any',
    license='MIT (see: LICENSE.txt)',
    keywords='Twitter, search',
    python_requires='>=3.9',

    install_requires=requirements,
)
