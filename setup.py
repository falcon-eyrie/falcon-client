from setuptools import setup
from distutils.core import Extension

# because we have namespace packages without __init__.py
# which are not detected automatically by find_packages()
# we need to explicitly specify the packages
packages = [
    "falcon_clients",
    "falcon_clients.server_control",
    "falcon_clients.plot_live",
]

setup(
    name="falcon_clients",
    version="1.0.0",
    entry_points={
        "console_scripts": [
            "simple_client=falcon_clients.server_control.ui.simple_client.simple_client:main",
            "live_plot_mua_stats=falcon_clients.plot_live.live_mua_stats:main",
            "live_plot_behavior=falcon_clients.plot_live.live_plot_behavior:main",
            "live_plot_decoding_error=falcon_clients.plot_live.live_plot_decoding_error:main",
            "live_plot_ripple_stats=falcon_clients.plot_live.live_ripple_stats:main",
            "graph_generator=falcon_clients.graph_generator.graph_generator:main",
        ]
    },
    author="Fabian Kloosterman",
    author_email="fabian.kloosterman@nerf.be",
    description="Kloosterman Lab Data Analysis Tools",
    license="GPL3",
    zip_safe=False,
    include_package_data=True,
)
