from setuptools import setup, find_packages

setup(
    name='render-md',
    version='0.3.0',
    packages=find_packages(),
    install_requires=['mistune>=3.0', 'pygments>=2.15', 'click>=8.0'],
    entry_points={'console_scripts': ['render-md=render_md.cli:cli']},
)
