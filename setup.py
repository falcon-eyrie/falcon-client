from setuptools import setup
from distutils.core import Extension

# because we have namespace packages without __init__.py
# which are not detected automatically by find_packages()
# we need to explicitly specify the packages
packages = [
    "falcon_clients",
    "falcon_clients.server_control",
]

setup(
    name="falcon_clients",
    version="1.0.0",
    author="Fabian Kloosterman",
    author_email="fabian.kloosterman@nerf.be",
    description="Kloosterman Lab Data Analysis Tools",
    license="GPL3",
    zip_safe=False,
    include_package_data=True,
)
