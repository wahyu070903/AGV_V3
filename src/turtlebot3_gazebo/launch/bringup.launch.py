import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    share_dir = get_package_share_directory('turtlebot3_gazebo')
    ps4_config = os.path.join(share_dir, 'params', 'ps4_teleop.yaml')
    headless = LaunchConfiguration('headless', default='false')

    world_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(share_dir, 'launch', 'turtlebot3_world.launch.py')
        ),
        launch_arguments={'headless': headless}.items()
    )

    rviz_config_file = os.path.join(
        share_dir,
        'rviz',
        'tb3_gazebo.rviz'
    )

    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[
            {
                'use_sim_time': True,
            }
        ],
    )

    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        output='screen'
    )

    teleop_node = Node(
        package='teleop_twist_joy',
        executable='teleop_node',
        name='teleop_twist_joy',
        parameters=[ps4_config],
        output='screen'
    )

    return LaunchDescription([
        world_launch,
        rviz2,
        joy_node,
        teleop_node
    ])