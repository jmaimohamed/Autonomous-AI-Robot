import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    
    # Packages
    nav_pkg = get_package_share_directory('robot_navigation')
    nav2_bringup_pkg = get_package_share_directory('nav2_bringup')
    slam_toolbox_pkg = get_package_share_directory('slam_toolbox')

    # Config Files
    slam_config = os.path.join(nav_pkg, 'config', 'mapper_params_online_async.yaml')
    nav2_config = os.path.join(nav_pkg, 'config', 'nav2_params.yaml')

    # 1. SLAM Node
    slam_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            slam_config,
            {'use_sim_time': True}
        ]
    )

    # 2. Nav2 Bringup (Navigation Stack)
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_pkg, 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'params_file': nav2_config,
            'use_sim_time': 'true'
        }.items()
    )

    return LaunchDescription([
        slam_node,
        nav2_launch
    ])
