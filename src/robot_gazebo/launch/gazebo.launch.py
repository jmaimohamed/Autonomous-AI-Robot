import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    
    # 1. Configuration Variables
    description_package = 'robot_description'
    gazebo_package = 'robot_gazebo'
    
    # 2. Path to the Xacro file (from the description package)
    pkg_description = get_package_share_directory(description_package)
    xacro_file = os.path.join(pkg_description, 'urdf', 'robot.urdf.xacro')
    
    # 3. Process the URDF
    robot_description_config = Command(['xacro ', xacro_file])
    
    # 4. Robot State Publisher (Publishes TF)
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': ParameterValue(robot_description_config, value_type=str),
            'use_sim_time': True 
        }]
    )

    # 5. Launch Gazebo (Empty World for now)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
    )

    # 6. Spawn the Robot
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description',
                   '-entity', 'my_bot'],
        output='screen'
    )

    return LaunchDescription([
        robot_state_publisher,
        gazebo,
        spawn_entity,
    ])
