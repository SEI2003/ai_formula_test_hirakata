from setuptools import setup, find_packages

package_name = 'ai_formula_test_hirakata'

setup(
    name=package_name,
    version='0.0.1',

    packages=find_packages(include=['experiment_nodes', 'experiment_nodes.*']),

    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
    ],

    install_requires=['setuptools'],
    zip_safe=True,

    maintainer='your_name',
    maintainer_email='your_email@example.com',

    description='ROS2 Foxy experiment package for square and figure-8 route driving using cmd_vel and odometry.',
    license='Apache License 2.0',

    tests_require=['pytest'],

    entry_points={
        'console_scripts': [
            'square_cmdvel_foxy = experiment_nodes.square_cmdvel_foxy:main',
            'square_odom_foxy = experiment_nodes.square_odom_foxy:main',
            'figure8_cmdvel_foxy = experiment_nodes.figure8_cmdvel_foxy:main',
            'figure8_odom_foxy = experiment_nodes.figure8_odom_foxy:main',
        ],
    },
)
