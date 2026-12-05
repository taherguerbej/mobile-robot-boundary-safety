import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # Packages
    pkg_bringup = get_package_share_directory('mobile_robot_bringup')
    pkg_gazebo  = get_package_share_directory('mobile_robot_gazebo')
    pkg_desc    = get_package_share_directory('mobile_robot_description')
    pkg_ros_gz  = get_package_share_directory('ros_gz_sim')

    # --- URDF (xacro) ---
    urdf_file = os.path.join(pkg_desc, 'urdf', 'turtlebot3_burger.urdf')

    robot_description = ParameterValue(
        Command(['xacro', ' ', urdf_file, ' ', 'namespace:=']),
        value_type=str
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[{
            'use_sim_time': True,
            'robot_description': robot_description
        }]
    )

    # --- Gazebo Fortress ---
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': PathJoinSubstitution([pkg_gazebo, 'worlds', 'world.sdf'])
        }.items(),
    )

    # --- Bridge ---
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='parameter_bridge',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            # IMPORTANT: switch to a TB3 bridge yaml (not skid one)
            'config_file': os.path.join(pkg_bringup, 'config', 'tb3_bridge.yaml'),
            'qos_overrides./tf_static.publisher.durability': 'transient_local',
        }],
    )

    # --- RViz ---
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', os.path.join(pkg_bringup, 'config', 'turtlebot3_nav2.rviz')],
        condition=IfCondition(LaunchConfiguration('rviz')),
    )

    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true', description='Open RViz'),
        gz_sim,
        bridge,
        robot_state_publisher,
        rviz,
    ])
