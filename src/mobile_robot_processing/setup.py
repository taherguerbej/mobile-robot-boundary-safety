from setuptools import find_packages, setup

package_name = 'mobile_robot_processing'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='test3',
    maintainer_email='test3@todo.todo',
    description='Mobile robot teleoperation + lidar processing',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'lidar_pc = mobile_robot_processing.lidar_to_pointcloud:main',
        ],
    },
)

