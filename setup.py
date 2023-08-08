from setuptools import find_packages, setup

setup(
    name='Netmox',
    version='0.1',
    description='A plugin for NetBox to synchronise virtualization documentation with Proxmox VE.',
    install_requires=[
        'requests',
    ],
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
)
