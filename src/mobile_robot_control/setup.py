from setuptools import find_packages, setup

package_name = 'mobile_robot_control'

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
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        'draw_circle = mobile_robot_control.draw_circle:main',
	    'scan_debug = mobile_robot_control.scan_debug:main',
        'keyboard_teleop = mobile_robot_control.keyboard_teleop:main',
        'patrol_node =mobile_robot_control.patrol_node:main',
        'rectangle_patrol_node =mobile_robot_control.rectangle_patrol_node:main',
        'csv_rectangle_patrol_node = mobile_robot_control.csv_rectangle_patrol_node:main',
        'boundary_hole_detector=mobile_robot_control.boundary_hole_detector:main',


        ],
    },
)
