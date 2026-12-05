from setuptools import find_packages, setup

package_name = 'mobile_robot_mapping_autonomy'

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
    maintainer='guerbej',
    maintainer_email='guerbej@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'mapping_node = mobile_robot_mapping_autonomy.mapping_node:main',
            'maps_Visualisation = mobile_robot_mapping_autonomy.maps_Visualisation:main',
        ],
    },
)
