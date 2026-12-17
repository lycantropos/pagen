import sys

from setuptools import find_packages, setup

project_base_url = 'https://github.com/lycantropos/pagen/'
download_url = project_base_url + 'archive/master.zip'
packages = find_packages(exclude=('tests', 'tests.*'))
if sys.implementation.name == 'cpython':
    from setuptools_rust import RustExtension

    setup(
        packages=packages,
        url=project_base_url,
        download_url=download_url,
        rust_extensions=[RustExtension('pagen._cpagen')],
        zip_safe=False,
    )
else:
    setup(packages=packages, url=project_base_url, download_url=download_url)
